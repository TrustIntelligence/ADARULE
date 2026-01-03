dtmc

// model for formula (G((_p_0) -> (F(_p_1)))) || (G((_p_0) -> (F(_p_1))))
init STATE=0&((_p_0 & !_p_1))  endinit

module example

  STATE:[0..2];
  _p_0: bool;
  _p_1: bool;

// commands for state 0
 [] (STATE=0)&(_p_0=true)&(_p_1=false)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
// commands for state 1
 [] (STATE=1)&(_p_0=false)&(_p_1=false)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=1)&(_p_0=false)&(_p_1=true)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=1)&(_p_0=true)&(_p_1=true)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=1)&(_p_0=true)&(_p_1=false)->1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=false);
// commands for state 2
 [] (STATE=2)&(_p_0=false)&(_p_1=true)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=2)&(_p_0=true)&(_p_1=true)->1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=1)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=1)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=2)&(_p_0=false)&(_p_1=false)->1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=false);
 [] (STATE=2)&(_p_0=true)&(_p_1=false)->1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=true) + 1/4:(STATE'=2)&(_p_0'=false)&(_p_1'=false) + 1/4:(STATE'=2)&(_p_0'=true)&(_p_1'=false);
endmodule

