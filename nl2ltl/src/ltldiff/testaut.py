import spot

import ltldiffprob
import subprocess

import random

aut = spot.automaton("ce.hoa")
print(aut.to_str("dot"))

aut = ltldiffprob.remove_useless_states(aut)

si = spot.scc_info(aut)

for scc in range(si.scc_count()):
    print("SCC", scc)
    print("useful: ", si.is_useful_scc(scc))

print(aut.to_str("dot"))
# sink_a = ltldiffprob.generate_sink_nba(aut)

r = random.Random()
print(r.random())
# exit(0)
count = 0
for a in spot.automata(f'randaut -b -u --seed={int(100 * r.random())} -H -Q12 -n1000 3|'):
    print("Input\n")
    print(a.to_str("hoa"))
    # a.purge_dead_states()
    sink_a = ltldiffprob.remove_useless_states(a)
    sink_a = ltldiffprob.generate_sink_nba(sink_a)
    # sink_a = ltldiffprob.generate_sink_nba(a)
    # sink_a = spot.complement(sink_a)
    a_file = open("a.hoa", "w")
    a_file.write(a.to_str("hoa"))
    a_file.close()
    
    s_file = open("s.hoa", "w")
    s_file.write(sink_a.to_str("hoa"))
    s_file.close()
    output = subprocess.call(["autfilt", "--equivalent-to=a.hoa", "s.hoa"])
    if output:
        print("Inequivalent")
        print(a.to_str("hoa"))
        print("Inequivalent")
        break
    else:
        print("Equivalent")
    count += 1
    # print(output)
    # break
    
print(f"{count} equivalent automata")
    
    