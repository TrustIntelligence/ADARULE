import spot
import buddy as bd
import argparse
import numpy as np
import re

from enum import Enum
import subprocess

from ltldiff import ltldiff
# import ltldiff
# from ltldiff  import is_bottom_scc
import buddy as bd

# the path to the PRISM model checker
PRISM_TOOL = "/home/homerwork/project/prism-4.8.1-linux64-x86/bin/prism"



# ================= formula related functions ==============

# lambda-based implementation
def multiple_replace(adict, text):
    # Create a regular expression from all of the dictionary keys
    regex = re.compile("|".join(map(re.escape, adict.keys())))
    # For each match, look up the corresponding value in the dictionary
    return regex.sub(lambda match: adict[match.group(0)], text)

# we need to be care that some propositions may collide with
# reserved identifiers in PRISM. So, we have to rename all propositions in
# numbers at first


def compute_new_formula(f1_str, f2_str):
    # print(f"We have input formula {f1_str} and {f2_str}")
    f1 = spot.formula(f1_str)
    f2 = spot.formula(f2_str)

    ap_set1 = spot.atomic_prop_collect(f1)
    ap_set2 = spot.atomic_prop_collect(f2)
    # print(type(ap_set1))

    ap_set = set()
    for ap in ap_set1:
        ap_set.add(ap)
    for ap in ap_set2:
        ap_set.add(ap)

    ap_str_list = []
    for ap in ap_set:
        ap_str_list.append(str(ap))

    ap_map = {}
    count = 0
    prefix = "_p_"
    for ap in ap_str_list:
        to_str = "(" + prefix + str(count) + ")"
        from_str = "(" + ap + ")"
        ap_map[from_str] = to_str
        # print(from_str + ' -> ' + to_str)
        # new_f_str = new_f_str.replace(str(ap), to_str)
        count += 1
    new_f1_str = spot.str_psl(f1, True)
    new_f1_str = multiple_replace(ap_map, new_f1_str)
    new_f2_str = spot.str_psl(f2, True)
    new_f2_str = multiple_replace(ap_map, new_f2_str)
    # print(f"Formula {f1_str} has been changed to {new_f1_str}")
    # print(f"Formula {f2_str} has been changed to {new_f2_str}")
    return new_f1_str, new_f2_str

def get_initial_formula(apset):
    # print(apset)
    # assume this is a list
    fst_ap = apset[0]
    # negations of those formulas
    neg_aps = [spot.formula.Not(ap) for ap in apset[1:]]
    if len(neg_aps) <= 0:
        return fst_ap

    aps = [fst_ap] + neg_aps
    return spot.formula.And(aps)


def modify_formula(apset, ltl_formula):
    init_formula = get_initial_formula(apset)
    ltl_formula = spot.formula.And([init_formula, spot.formula.X(ltl_formula)])
    return ltl_formula


def ltl_to_ba(formula):
# MYADD
# def ltl_to_ba(formula_str):
#     formula = spot.formula(formula_str)
    try:
        apset = spot.atomic_prop_collect(formula)
        # prism does not support uniform distribution over initial states
        # we need to make a new initial state
        ## these are all formulas
        apset = [ap for ap in apset]
        ltl_formula = spot.formula(formula)
        ltl_formula = modify_formula(apset, ltl_formula)
        # print(f"Changed {formula} to {ltl_formula.to_str('spot')}")
        automaton = spot.translate(ltl_formula, "Buchi")
        # print(f"Translated {ltl_formula.to_str('spot')} to BA:")
        # print(automaton.to_str("hoa"))
        # print(automaton.to_str("dot"))
        # propset = spot.atomic_prop_collect_as_bdd(ltl_formula, automaton)
        # print(apset)
        return automaton, apset
    except TypeError as e:
        print(f"TypeError: {e}")
        return None, None

def remove_useless_states(nba):
    si = spot.scc_info(nba)
    useless = set()
    
    count = 0
    state_map = {}
    for state in range(nba.num_states()):
        is_useful = si.is_useful_state(state)
        if not is_useful:
            useless.add(state)
        else:
            state_map[state] = count
            count += 1
    
    if len(useless) <= 0:
        return nba
    # now we need to remove all useless states
    bdict = nba.get_dict()
    aut = spot.make_twa_graph(bdict)
    aut.set_acceptance(1, "Inf(0)")
    aut.copy_ap_of(nba)
    
    if count <= 0:
        # empty nba
        aut.new_states(1)
        aut.set_init_state(0)
        return aut 
    
    aut.new_states(count)
    # transitions
    for src in range(nba.num_states()):
        if src in useless:
            continue
        for edge in nba.out(src):
            if edge.dst in useless:
                continue
            if edge.acc.has(0):
                aut.new_acc_edge(
                    state_map[src], state_map[edge.dst], edge.cond
                )
            else:
                aut.new_edge(state_map[src], state_map[edge.dst], edge.cond)
    # now initial state
    aut.set_init_state(state_map[nba.get_init_state_number()])
    
    return aut

# the idea is to make all accepting SCCs a bottom accepting SCC
def generate_sink_nba(nba):
    
    nba = remove_useless_states(nba)
    
    bdict = nba.get_dict()
    aut = spot.make_twa_graph(bdict)
    aut.set_acceptance(1, "Inf(0)")
    aut.copy_ap_of(nba)

    # 1. find all accepting not bottom SCCs
    si = spot.scc_info(nba)
    acc_nbsccs = set()
    for scc in range(si.scc_count()):
        is_acc = si.is_accepting_scc(scc)
        is_bscc = ltldiff.is_bottom_scc(scc, si)
        if is_acc and (not is_bscc):
            acc_nbsccs.add(scc)
    # we obtain all the states that have two copies
    acc_nbscc_states = set()
    for scc in acc_nbsccs:
        acc_nbscc_states = acc_nbscc_states.union(si.states_of(scc))
    # print(acc_nbscc_states)

    # now, we need all copies of the states in nba
    # and the copies
    state_map = {}
    for state in range(nba.num_states()):
        state_map[(state, 0)] = state
    count = nba.num_states()
    for state in acc_nbscc_states:
        state_map[(state, 1)] = count
        count = count + 1

    aut.new_states(count)
    init_nba_state = nba.get_init_state_number()
    # we set the initial state
    aut.set_init_state(state_map[(init_nba_state, 0)])

    # now we need to create the edges
    for src in range(nba.num_states()):
        src_scc_id = si.scc_of(src)
        for edge in nba.out(src):
            # only if it is bottom scc, we allow accepting SCC
            if edge.acc.has(0) and ltldiff.is_bottom_scc(src_scc_id, si):
                aut.new_acc_edge(
                    state_map[(src, 0)], state_map[(edge.dst, 0)], edge.cond
                )
            else:
                aut.new_edge(state_map[(src, 0)], state_map[(edge.dst, 0)], edge.cond)
            # if the successor is in non bottom accepting scc
            if si.scc_of(edge.dst) in acc_nbsccs:
                aut.new_edge(state_map[(src, 0)], state_map[(edge.dst, 1)], edge.cond)

    # now we define all the edges within the bottom SCC
    for src in acc_nbscc_states:
        src_scc_id = si.scc_of(src)
        for edge in nba.out(src):
            dst_scc_id = si.scc_of(edge.dst)
            if src_scc_id != dst_scc_id:
                continue
            # if they are in the same accepting SCC
            if edge.acc.has(0):
                aut.new_acc_edge(state_map[(src, 1)], state_map[(edge.dst, 1)], edge.cond)
            else:
                aut.new_edge(state_map[(src, 1)], state_map[(edge.dst, 1)], edge.cond)

    # print("Make the corresponding Buchi accept only in sink SCCs:")
    # print(aut.to_str("hoa"))
    # print(aut.to_str("dot"))

    return aut


# ================= PRISM related functions ==============

STATE_VAR_NAME = "STATE"
# COPY_VAR_NAME = "COPY"


def define_variables(prism_file, automaton, apset):
    upper_bound = automaton.num_states() - 1
    if upper_bound == 0:
        upper_bound = 1
    prism_file.write(f"  {STATE_VAR_NAME}:[0..{upper_bound}];\n")
    # prism_file.write(f"  {COPY_VAR_NAME}:[0..1];\n")
    for ap in apset:
        prism_file.write(f"  {ap}: bool;\n")
    prism_file.write("\n")


def define_multiple_inits(prism_file, automaton):
    prism_file.write("init")
    init_state = automaton.get_init_state_number()
    # prism_file.write(f" {STATE_VAR_NAME}={init_state}&{COPY_VAR_NAME}=0&(")
    prism_file.write(f" {STATE_VAR_NAME}={init_state}")

    # we need to check which labels lead to nondeterministic
    # choices
    letter_set = set()
    first = True
    all_cond = bd.bddfalse
    for edge in automaton.out(init_state):
        all_cond |= edge.cond

    if all_cond == bd.bddtrue:
        prism_file.write("  endinit\n\n")
        return

    # otherwise
    prism_file.write("&(")

    for edge in automaton.out(init_state):
        if edge.cond in letter_set:
            continue
        # we need to add this to initial
        letter_set.add(edge.cond)
        # automaton.get_dict()
        # spot.bdd_to_formula
        if not first:
            prism_file.write(" | ")
        first = False
        prism_file.write(
            "(" + spot.bdd_format_formula(automaton.get_dict(), edge.cond) + ")"
        )
    prism_file.write(")")
    prism_file.write("  endinit\n\n")


def prepare_state_array(automaton):
    # should be a map from a letter to a set of states
    state_array = [{} for i in range(automaton.num_states())]
    for src in range(automaton.num_states()):
        for edge in automaton.out(src):
            succ_set = state_array[src].setdefault(edge.cond, set())
            succ_set.add(edge.dst)
            state_array[src][edge.cond] = succ_set

    # print
    # count = 0
    # for state_dict in state_array:
    #     print(count)
    #     for key, val in state_dict.items():
    #         print(spot.bdd_format_formula(automaton.get_dict(), key), val)
    #     count += 1

    return state_array


def define_update_for_formula(dict, apset, cond, primed):
    ap_list = [ap for ap in apset]
    formulas = [spot.formula(ap) for ap in ap_list]
    ap_bdd_set = [bd.bdd_ithvar(dict.varnum(f)) for f in formulas]

    # print("formula:", spot.bdd_format_formula(dict, cond))
    update_str = ""
    for i in range(len(formulas)):
        ap = ap_list[i]
        inter = ap_bdd_set[i] & cond
        var_str = f"{ap}"
        if primed:
            var_str += "'"
        if bd.bddfalse != inter:
            var_str += "=true"
        else:
            var_str += "=false"

        # print(var_str)
        update_str += "&(" + var_str + ")"

    return update_str


def define_command_for_state(prism_file, automaton, state_array, state, apset):

    prism_file.write(f"// commands for state {state}\n")

    aut_dict = automaton.get_dict()
    state_dict = state_array[state]
    # num_letters = len(state_dict)
    # print(f"number of letters for {state}: ")
    for letter, succs in state_dict.items():
        command = " [] "
        command += (
            f"({STATE_VAR_NAME}={state})"
            + define_update_for_formula(aut_dict, apset, letter, False)
            + "->"
        )
        succ_with_props = []

        # now we compute the probability of each successor
        # num_succs = len(succs)
        # for succ in succs:
        #     num_keys = len(state_array[succ].keys())
        #     dividend = num_succs * num_keys
        #     succ_with_props += [ (dividend, succ, key) for key in state_array[succ].keys()]

        ## alternatively, we can ask for equal prob for each letter
        local_dict = {}
        for succ in succs:
            for key in state_array[succ].keys():
                succ_set = local_dict.setdefault(key, set())
                succ_set.add(succ)
                local_dict[key] = succ_set

        num_letters = len(local_dict)
        for key, succs in local_dict.items():
            num_succs = len(succs)
            dividend = num_succs * num_letters
            succ_with_props += [(dividend, succ, key) for succ in succs]

        first = True
        for dividend, succ, prop in succ_with_props:
            if not first:
                command += " + "
            first = False
            command += (
                f"1/{dividend}:"
                + f"({STATE_VAR_NAME}'={succ})"
                + define_update_for_formula(aut_dict, apset, prop, True)
            )

        command += ";\n"

        prism_file.write(command)


# given a limit deterministic Buchi automaton, which has nondeterminism
# between the initial component and accepting component
def generate_prism_mdp(automaton, apset, formula, file_name):
    prism_file = open(file_name, "w")
    prism_file.write("dtmc\n\n")
    prism_file.write(f"// model for formula {formula}\n")
    define_multiple_inits(prism_file, automaton)

    prism_file.write("module example\n\n")

    define_variables(prism_file, automaton, apset)

    # now we prepare for the transitions
    state_array = prepare_state_array(automaton)

    for state in range(automaton.num_states()):
        define_command_for_state(prism_file, automaton, state_array, state, apset)

    prism_file.write("endmodule\n\n")
    prism_file.close()
    # prepare_state_array(automaton)


def parse_arguments():
    # Create the argument parser
    parser = argparse.ArgumentParser(
        description="Generate DPA for the given LTL formulas and compute the probability under uniform distribution."
    )

    # Add arguments for the two formulas and the option to choose between DRA or LDBA
    parser.add_argument("P1", type=str, help="The first LTL formula P1 (e.g., 'F a').")
    parser.add_argument("P2", type=str, help="The second LTL formula P2 (e.g., 'G b').")
    parser.add_argument("--out", type=str, help="File to output PRISM file")
    parser.add_argument("--prop", type=str, help="File to output Property file")

    # Parse the arguments
    args = parser.parse_args()

    return args


def generate_prism_prop(P1, P2, apset, file_name):
    prism_file = open(file_name, "w")
    formula = spot.formula(f"(({P1}) & !({P2})) | (!({P1}) & ({P2}))")
    # print(formula)
    formula = modify_formula(apset, formula)
    formula = spot.negative_normal_form(formula)
    formula_str = formula.to_str("spot", parenth=True)
    prism_file.write(f"P=?[{formula_str}]")
    prism_file.close()


def model_check(model_file, prop_file):
    # print("Calling PRISM model checker...")
    result = subprocess.run(
        [PRISM_TOOL, model_file, prop_file], capture_output=True,text=True
    )
    output = result.stdout
    error_output = result.stderr

    if error_output:
        print("Error output:", error_output)

    # now process the result
    pattern = r"Result: \s*([+-]?\d*\.\d+|\d+)"
    m = re.search(pattern, output)
    # print(output)

    if m:
        prob = float(m.group(1))
        print(f"Difference probablity: {prob}")
        return prob
    else:
        print("Not found")

    return None

# ================= MAIN functions ==============

def compute_diff_prob(phi, psi, model_file, prop_file):
    # we first process the formulas
    f1_str = phi.replace("!", "! ")
    f2_str = psi.replace("!", "! ")
    # print("======================================")
    # print(f"The Buchi automaton A for \"{f1_str}\" is formalised in HOA format as follows:")
    aut_A, _ = ltl_to_ba(f1_str)
    # print(aut_A.to_str("HOA") + "\n")
    # print(f"The Buchi automaton B for \"{f2_str}\" is formalised in HOA format as follows:")
    aut_B, _ = ltl_to_ba(f2_str)
    #MYADD
    if aut_A is None or aut_B is None:
        print("One of the automata (aut_A or aut_B) is None, cannot proceed with computation.")
        return None, None, None, None, None

    # print(aut_B.to_str("HOA") + "\n")
    f_str = f"(!({f1_str}) & ({f2_str})) || (({f1_str}) & !({f2_str}))"
    aut_C, _ =ltl_to_ba(f_str)
    word = ""
    if aut_C.is_empty():
        print(f"Formulas \"{f1_str}\" and \"{f2_str}\" are equivalent; in other words, automata A and B accept same set of infinite words." )
    else:
        word = aut_C.accepting_word()
        print(f"Formulas \"{f1_str}\" and \"{f2_str}\" are inequivalent; that is, automata A and B do not accept the same set of words. For instance, a witness for the inequivalence is {word} and furthermore, every word accepted by the following Buchi automaton C is a counterexample to the equivalence of A and B:")
        print(aut_C.to_str("HOA"))
    # if aut_C is not None:
    #     if aut_C.is_empty():
    #         print(f"Formulas \"{f1_str}\" and \"{f2_str}\" are equivalent; in other words, automata A and B accept same set of infinite words.")
    #     else:
    #         word = aut_C.accepting_word()
    #         print(f"Formulas \"{f1_str}\" and \"{f2_str}\" are inequivalent; that is, automata A and B do not accept the same set of words. For instance, a witness for the inequivalence is {word} and furthermore, every word accepted by the following Buchi automaton C is a counterexample to the equivalence of A and B:")
    #         print(aut_C.to_str("HOA"))
    # else:
    #     print("aut_C is None, cannot perform equivalence check.")
    print("======================================")
    ## we change the propositions in this two formulas
    phi, psi = compute_new_formula(f1_str, f2_str)

    formula = f"({phi}) || ({psi})"
    automaton, apset = ltl_to_ba(formula)
    automaton = generate_sink_nba(automaton)
    automaton = spot.split_edges(automaton)
    # print("input:\n", automaton.to_str("dot"))
    for ap in apset:
        automaton.register_ap(ap)
    # now we create a Markov chain as the model
    # print("Generating PRISM model and property...")
    generate_prism_mdp(automaton, apset, formula, model_file)
    generate_prism_prop(phi, psi, apset, prop_file)
    # get_two_components(automaton)
    # return model_check(model_file, prop_file)
       
    # aut_A_str = aut_A.to_str("HOA") if aut_A is not None else "aut_A is None"
    # aut_B_str = aut_B.to_str("HOA") if aut_B is not None else "aut_B is None"
    
    # return model_check(model_file, prop_file), aut_A_str, aut_B_str
    word = word.to_str("HOA") if hasattr(word, 'to_str') else str(word)
    return model_check(model_file, prop_file),aut_A.to_str("HOA"),aut_B.to_str("HOA"), word, aut_C.to_str("HOA")


def main():
    # Parse the command-line arguments
    args = parse_arguments()
    compute_diff_prob(args.P1, args.P2, args.out, args.prop)


if __name__ == "__main__":
    main()


# G(a->Fe)	G(a->F(e))
# python src/ltldiff/ltldiffprob2.py "G ( b -> ( X ( c U ( a | G c ) ) ) )" "G(a->F(e))" --out "model.pm" --prop "prop.pctl"