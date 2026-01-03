# import sys
# from IPython.display import display

import spot
import buddy as bd
import argparse
import numpy as np
import re

from enum import Enum
import subprocess

import ltldiff
import buddy as bd

# from spot.jupyter import display_inline

# spot.setup(show_default=".bans")
OWLTOOL = "./owl"
LDBAFILE = "ldba.hoa"

PRISM_TOOL="/home/homerwork/project/prism-4.8.1-linux64-x86/bin/prism"

def get_initial_formula(apset):
    print(apset)
    # assume this is a list
    fst_ap = apset[0]
    # negations of those formulas
    neg_aps = [ spot.formula.Not(ap) for ap in apset[1:]]
    if len(neg_aps) <= 0:
        return fst_ap
    
    aps = [fst_ap] + neg_aps
    return spot.formula.And(aps)

def modify_formula(apset, ltl_formula):
    init_formula = get_initial_formula(apset)
    ltl_formula = spot.formula.And([init_formula, spot.formula.X(ltl_formula)])
    return ltl_formula
    
def ltl_to_ba(formula):
    apset = spot.atomic_prop_collect(formula)
    # prism does not support uniform distribution over initial states
    # we need to make a new initial state
    ## these are all formulas
    apset = [ ap for ap in apset]
    ltl_formula = spot.formula(formula)
    ltl_formula = modify_formula(apset, ltl_formula)
    automaton = spot.translate(ltl_formula, "Buchi")
    print(automaton.to_str("hoa"))
    print(automaton.to_str("dot"))
    propset = spot.atomic_prop_collect_as_bdd(ltl_formula, automaton)
    
    print(apset)

    return automaton, propset, apset

# the idea is to make all accepting SCCs a bottom accepting SCC
def generate_sink_nba(nba):
    
    bdict = nba.get_dict()
    aut = spot.make_twa_graph(bdict)
    aut.set_acceptance(1, "Inf(0)")
    aut.copy_ap_of(nba)
    
    #1. find all accepting not bottom SCCs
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
                aut.new_acc_edge(state_map[(src, 0)], state_map[(edge.dst, 0)], edge.cond)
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
                aut.new_edge(state_map[(src, 1)], state_map[(edge.dst, 1)], edge.cond)
    
    print("Modified:\n", aut.to_str("dot")) 
    
    return aut


STATE_VAR_NAME = "STATE"
COPY_VAR_NAME = "COPY"
    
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
        prism_file.write("(" + spot.bdd_format_formula(automaton.get_dict(), edge.cond) + ")")
    prism_file.write(")")
    prism_file.write("  endinit\n\n")
    
def prepare_state_array(automaton):
    # should be a map from a letter to a set of states
    state_array = [ {} for i in range(automaton.num_states())]
    for src in range(automaton.num_states()):
        for edge in automaton.out(src):
            succ_set = state_array[src].setdefault(edge.cond, set())
            succ_set.add(edge.dst)
            state_array[src][edge.cond] = succ_set
            
    # print
    count = 0
    for state_dict in state_array:
        print(count)
        for key, val in state_dict.items():
            print(spot.bdd_format_formula(automaton.get_dict(), key), val)
        count += 1
        
    return state_array

def define_update_for_formula(dict, apset, cond, primed):
    ap_list = [ ap for ap in apset]
    formulas = [spot.formula(ap) for ap in ap_list]
    ap_bdd_set = [bd.bdd_ithvar( dict.varnum(f)) for f in formulas]
    
    print("formula:", spot.bdd_format_formula(dict, cond))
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
        
        print(var_str)
        update_str += "&(" + var_str + ")"
    
    return update_str
            
            
        
    
    
    
def define_command_for_state(prism_file, automaton, state_array, state, propset, apset):
    
    prism_file.write(f"// commands for state {state}\n")
    
    aut_dict = automaton.get_dict()
    state_dict = state_array[state]
    # num_letters = len(state_dict)
    print(f"number of letters for {state}: ")
    for letter, succs in state_dict.items():
        command = " [] "
        command += f"({STATE_VAR_NAME}={state})" + define_update_for_formula(aut_dict, apset, letter, False) + "->"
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
            succ_with_props += [ (dividend, succ, key) for succ in succs]
        
        first = True
        for (dividend, succ, prop) in succ_with_props:
            if not first:
                command += " + "
            first = False
            command += f"1/{dividend}:" + f"({STATE_VAR_NAME}'={succ})" + define_update_for_formula(aut_dict, apset, prop, True) 
        
        command += ";\n"
        
        prism_file.write(command)            
        
    
    
# given a limit deterministic Buchi automaton, which has nondeterminism
# between the initial component and accepting component
def generate_prism_mdp(automaton, propset, apset, formula, file_name):
    prism_file = open(file_name, "w")
    prism_file.write("dtmc\n\n")
    prism_file.write(f"// model for formula {formula}\n")
    define_multiple_inits(prism_file, automaton)

    prism_file.write("module example\n\n")
    
    define_variables(prism_file, automaton, apset)
    
    # now we prepare for the transitions
    state_array = prepare_state_array(automaton)
    
    for state in range(automaton.num_states()):
        define_command_for_state(prism_file, automaton, state_array, state, propset, apset)
    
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
    parser.add_argument('--out', type=str, help='File to output PRISM file')
    parser.add_argument('--prop', type=str, help='File to output Property file')

    # Parse the arguments
    args = parser.parse_args()

    return args

def generate_prism_prop(P1, P2, apset, file_name):
    prism_file = open(file_name, "w")
    formula = spot.formula(f"(({P1}) & !({P2})) | (!({P1}) & ({P2}))")
    print(formula)
    formula = modify_formula(apset, formula)
    formula = spot.negative_normal_form(formula)
    formula_str = formula.to_str("spot", parenth=True)
    prism_file.write(f"P=?[{formula_str}]")
    prism_file.close()
    
def compute_diffprob(model_file, prop_file):
    result = subprocess.run([PRISM_TOOL, model_file, prop_file], capture_output=True, text=True)
    output = result.stdout
    error_output = result.stderr
    
    if error_output:
        print("Error output:", error_output)
    
    # now process the result
    pattern = r"Result: \s*([+-]?\d*\.\d+|\d+)"
    m = re.search(pattern, output)
    
    if m:
        print(output)
        prob = float(m.group(1))
        print(f"Difference probablity: {prob}")
        return prob
    else:
        print("Not found")
        
    return None 
    

def main():
    # Parse the command-line arguments
    args = parse_arguments()
    formula = f"({args.P1}) || ({args.P2})"
    # automaton, propset, apset = ltl_to_ldba(formula)
    automaton, propset, apset = ltl_to_ba(formula)
    automaton = generate_sink_nba(automaton)
    automaton = spot.split_edges(automaton)
    print("input:\n", automaton.to_str("dot"))
    for ap in apset:
        automaton.register_ap(ap)
    # now we create a Markov chain as the model
    generate_prism_mdp(automaton, propset, apset, formula, args.out)
    generate_prism_prop(args.P1, args.P2, apset, args.prop)
    # get_two_components(automaton)
    compute_diffprob(args.out, args.prop)
    
    
if __name__ == "__main__":
    main()

# =========================================================================

# to make sure it is limit deterministic, we 
# call OWL to do the conversion
# the idea is the following:
#   1. we remove all useless states
#   2. resolve each transition gets equal prob.
#   3. further, if a letter has multiple successor, then it is different action.
#   4. for an accepting but nonbottom scc, we either choose to stay or treat it like a normal nonaccepting scc
#   5. for accepting bottom scc, uniform distribution over outgoing transitions

# note that the initial component may have sink accepting state
def ltl_to_ldba(formula):
    ltl_formula = spot.formula(formula)
    subprocess.call([OWLTOOL, "ltl2ldba", "-f", formula, "-o", LDBAFILE])
    automaton = spot.automaton(LDBAFILE)
    print(automaton.to_str("dot"))
    # use explicit labels for transitions
    automaton = spot.split_edges(automaton)
    propset = spot.atomic_prop_collect_as_bdd(ltl_formula, automaton)
    
    print(automaton.to_str("hoa"))
    print(automaton.to_str("dot"))
    
    apset = spot.atomic_prop_collect(formula)
    print(apset)

    return automaton, propset, apset
    # print(propset)

def is_nontrivial_scc(scc, si):
    scc_states = si.states_of(scc)
    if len(scc_states) > 1:
        return True
    for src in scc_states:
        has_loop = False
        for e in si.get_aut().out(src):
            if (e.dst in scc_states):
                has_loop = True
        # has only one state
        return has_loop
    return False

def is_det_scc(scc, si):
    scc_states = si.states_of(scc)
    for src in scc_states:
        prev_letters = set()
        for e in si.get_aut().out(src):
            if e.cond in prev_letters:
                return False
            else:
                prev_letters.add(e.cond)
    return True


def find_acc_sccs(automaton):
    si = spot.scc_info(automaton)
    acc_bsccs = set()
    acc_nbsccs = set()
    for scc in range(si.scc_count()):
        is_nontrivial = is_nontrivial_scc(scc, si)
        is_acc = si.is_accepting_scc(scc)
        is_bscc = ltldiff.is_bottom_scc(scc, si)
        if is_nontrivial and is_acc and is_bscc:
            acc_bsccs.add(scc)
            print("bottom acc_scc", scc, si.states_of(scc))
        elif is_nontrivial and is_acc and (not is_bscc):
            acc_nbsccs.add(scc)
            print("non bottom acc_scc", scc, si.states_of(scc))
    
    return acc_bsccs, acc_nbsccs

def prepare_states(automaton):
    
    state_map = [set() for src in range(num_states)]
    out_trans = [{} for src in range(num_states)]
    num_states = automaton.num_states()
    for src in range(num_states):
        letters = set()
        for edge in automaton.out(src):
            letters.add(edge.cond)
            
            
            
# we need to decide which states are in the initial component
# and which states are in the accepting component
# an SCC is in the initial component if there are no
# 

def get_two_components(automaton):
    num_states = automaton.num_states()
    si = spot.scc_info(automaton)
    prevs_map = { i:set() for i in range(si.scc_count())}
    bsccs = []
    ndet_sccs = set()
    for i in range(si.scc_count()):
        print("det_scc?: ", is_det_scc(i, si))
        if ltldiff.is_bottom_scc(i, si):
            bsccs.append(i)
        if not is_det_scc(i, si):
            ndet_sccs.add(i)
        for j in si.succ(i):
            print(f"{i} -> {j}")
            prevs_map[j].add(i)
    
    print(prevs_map)   
    print("bscc: ", bsccs)  
    print("ndet: ", ndet_sccs) 
    # we need to start with bottom sccs