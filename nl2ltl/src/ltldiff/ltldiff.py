# import sys
# from IPython.display import display

import spot
import buddy as bd
import argparse
import numpy as np

from enum import Enum
import subprocess

# from spot.jupyter import display_inline

# spot.setup(show_default=".bans")
OWLTOOL = "./owl"
LDBAFILE = "ldba.hoa"

class Operation(Enum):
    DIFF = 0
    INTER = 1
    UNION = 2
    COMP = 3

    
def get_formula(P1, P2, op):
    formula = None
    if op == Operation.DIFF:
        formula = f"(({P1}) && !({P2})) || (!({P1}) && ({P2}))"
    elif op == Operation.INTER:
        formula = f"(({P1}) && ({P2}))"
    elif op == Operation.UNION:
        formula = f"({P1}) || ({P2})"
    else:
        formula = f"!({P1}) && !({P2})"
    return formula

# to make sure it is limit deterministic, we 
# call OWL to do the conversion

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

def ltl_to_ldba(P1, P2, op):
    formula = get_formula(P1, P2, op)
    ltl_formula = spot.formula(formula)
    subprocess.call([OWLTOOL, "ltl2ldba", "-f", formula, "-o", LDBAFILE])
    automaton = spot.automaton(LDBAFILE)
    propset = spot.atomic_prop_collect_as_bdd(ltl_formula, automaton)
    
    print(automaton.to_str("hoa"))
    print(automaton.to_str("dot"))
    
    si = spot.scc_info(automaton)
    for scc in range(si.scc_count()):
        is_nontrivial = is_nontrivial_scc(scc, si)
        is_acc = si.is_accepting_scc(scc)
        if is_nontrivial and is_acc:
            print("acc_scc", scc, si.states_of(scc))
        elif is_nontrivial:
            print("rej_scc", scc, si.states_of(scc))
    
    
    return automaton, propset
    # print(propset)
    


def ltl_to_dpa(P1, P2, op):
    formula = get_formula(P1, P2, op)
    # f1 = spot.formula(P1)
    # f2 = spot.formula(P2)
    # print(f1, f2)
    # Parse the formula into a Spot LTL object
    ltl_formula = spot.formula(formula)
    automaton = ltl_formula.translate("Parity", "Deterministic", "Complete")
    propset = spot.atomic_prop_collect_as_bdd(ltl_formula, automaton)

    # print(propset)

    # Print the resulting automaton
    print(automaton.to_str("hoa"))
    # automaton.show("v")
    return automaton, propset


def is_bottom_scc(scc, si):
    scc_states = si.states_of(scc)
    for src in scc_states:
        for e in si.get_aut().out(src):
            if not (e.dst in scc_states):
                return False
    return True


def compute_bsccs(automaton):
    pos_sccs = set()
    neg_sccs = set()
    si = spot.scc_info(automaton)
    for scc in range(si.scc_count()):
        is_bscc = is_bottom_scc(scc, si)
        is_acc = si.is_maximally_accepting_scc(scc)
        if is_bscc and is_acc:
            pos_sccs.add(scc)
        elif is_bscc and (not is_acc):
            neg_sccs.add(scc)

    return pos_sccs, neg_sccs


def solve_lineq(automaton, propset, pos_sccs, neg_sccs):
    # spot.decompose_scc(si, '0,1')
    num_states = automaton.num_states()
    total_num_assignments = bd.bdd_satcountset(bd.bddtrue, propset)
    si = spot.scc_info(automaton)

    left_coefficents = []
    right_coefficients = []

    for src in range(num_states):
        vec = [0 for s in range(num_states)]
        vec[src] = 1
        scc_num = si.scc_of(src)
        if scc_num in pos_sccs:
            left_coefficents.append(vec)
            right_coefficients.append(1)
            continue
        elif scc_num in neg_sccs:
            left_coefficents.append(vec)
            right_coefficients.append(0)
            continue

        ## normal states
        for edge in automaton.out(src):
            num_assignments = bd.bdd_satcountset(edge.cond, propset)
            # we may have self loop here
            vec[edge.dst] = vec[edge.dst] - num_assignments / total_num_assignments

        left_coefficents.append(vec)
        right_coefficients.append(0)

    A = np.array(left_coefficents)
    b = np.array(right_coefficients)

    print(A, b)
    x = np.linalg.solve(A, b)
    print("Solution:", x)

    return x[automaton.get_init_state_number()]


# def find_sccs(automaton, propset):

#     si = spot.scc_info(automaton)
#     for scc in range(si.scc_count()):
#         print(f"SCC #{scc} contains states {si.states_of(scc)}")
#         print(f"is_accepting: {si.is_accepting_scc(scc)}")
#         print(f"is_max_accepting: {si.is_maximally_accepting_scc(scc)}")
#         print(f"is_bscc: {is_bscc(scc, si)}")
#     display(automaton)
#     # spot.decompose_scc(si, '0,1')
#     for e in automaton.edges():
#         print(f"{e.cond.id()},{e.src}->{e.dst}")
#         print(f"{e.cond.id()}, {bd.bdd_satcountset(e.cond, propset)} ")
#         print(f"{e.cond.id()}, {bd.bdd_printset(e.cond)} ")

#         # print(f"{e.cond.id()}, {bd.bdd_allsat(e.cond, allsat_handler)} ")
#     print(f"{bd.bddtrue}, {bd.bdd_satcountset(bd.bddtrue, propset)} ")

# given a limit deterministic Buchi automaton, which has nondeterminism
# between the initial component and accepting component
def generate_prism_mdp(automaton, propset):
    pass


def compute_diff_prob(phi, psi, op=Operation.DIFF):
    # Generate the automaton based on the provided formulas and the choice of DRA/LDBA
    automaton, propset = ltl_to_dpa(phi, psi, op)
    pos_sccs, neg_sccs = compute_bsccs(automaton)

    init_prob = solve_lineq(automaton, propset, pos_sccs, neg_sccs)

    return init_prob

choices = {}

def parse_arguments():
    # Create the argument parser
    parser = argparse.ArgumentParser(
        description="Generate DPA for the given LTL formulas and compute the probability under uniform distribution."
    )

    # Add arguments for the two formulas and the option to choose between DRA or LDBA
    parser.add_argument("P1", type=str, help="The first LTL formula P1 (e.g., 'F a').")
    parser.add_argument("P2", type=str, help="The second LTL formula P2 (e.g., 'G b').")
    parser.add_argument('--op', type=Operation, required=False, default=Operation.DIFF,
                        help='choose the operation for the formulas')

    # Parse the arguments
    args = parser.parse_args()

    return args


def main():
    # Parse the command-line arguments
    args = parse_arguments()
    prob = compute_diff_prob(args.P1, args.P2)

    print("Proability:", prob)
    ltl_to_ldba(args.P1, args.P2, Operation.UNION)


if __name__ == "__main__":
    main()
