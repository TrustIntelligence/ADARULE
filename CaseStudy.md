To clearly show the rule induction ablity of our method, we demostrate the examples of four datasets as below. *In all four cases, the guideline was derived from the training sample that failed conversion, and applied to test sample with different wording but logically similar content, guiding the test sample to correctly generate LTL.*

**LangNL dataset example**  
**Train**  
`training NL`:you are prohibited from not going to AP4, AP3, AP5, AP2 and AP1 forever.  
`Ground-truth LTL`: G(F(AP1)) & (G(F(AP2)) & (G(F(AP3)) & (G(F(AP4)) & G(F(AP5)))))  
`Predicted LTL (Incorrect)`: F(AP4 | AP3 | AP5 | AP2 | AP1)  
`The guideline`: For statements involving "prohibited from not" or similar double negatives, first simplify the natural language to a positive requirement (e.g., "must eventually") before translating to LTL, ensuring the correct temporal operators (e.g., "G" for always, "F" for eventually) are applied to the positive form.    
**Inference**  
`test NL`: you are not allowed to cease exploring AP1, AP2, AP3, AP4 and AP5.  
`Ground-truth LTL`: G(F AP1 & F AP2 & F AP3 & F AP4 & F AP5)  
`Predicted LTL (Correct)`: G(F AP1 & F AP2 & F AP3 & F AP4 & F AP5)  

**SynthNL dataset example**  
**Train**  
`training NL`: as either the AP1 or the AP2, it is going to happen that both a AP1 and the AP3.  
`Ground-truth LTL`: G(( AP1 | AP2 ) -> F( AP1 & AP3))  
`Predicted LTL (Incorrect)`: F((AP1 | AP2) & (AP1 & AP3))   
`The guideline`: For statements involving conditional or implicative relationships (e.g., "if...then," "as...it is going to happen"), ensure that the implication (->) or globally followed by implication (G(... -> ...)) is used to represent the logical dependency between the conditions.   
**Inference**   
`test NL`: if either the AP1 or the AP2 then it is going to happen that the AP3.   
`Ground-truth LTL`: G(( AP1 | AP2 ) -> F AP3)   
`Predicted LTL (Correct)`: G((AP1 | AP2) -> F AP3)    

**SpecNL dataset example**  
**Train**   
`training NL`: Whenever AP1 holds, AP2 must hold in the next two steps.   
`Ground-truth LTL`: G(AP1 -> (XAP2 | X(X(AP2))))    
`Predicted LTL (Incorrect)`: G(AP1 -> (X AP2 & X X AP2))   
`The guideline`: For statements involving "next N steps," ensure that the "next" (X) operator is nested to cover all required future states without skipping any, and use logical OR (|) to combine intermediate states where the condition may hold, while maintaining strict sequencing by enforcing the condition within the specified steps.   
**Inference**   
`test NL`: Whenever AP1 and AP2 holds, AP3 should hold in the next four steps.   
`Ground-truth LTL`: G((AP1 & AP2) -> ((X AP3) | (X(X AP3)) | (X (X(X AP3))) | (X(X(X(X AP3))))))   
`Predicted LTL (Correct)`: G((AP1 & AP2) -> ((X AP3) | (X(X AP3)) | (X (X(X AP3))) | (X(X(X(X AP3))))))   

**ConfoNL dataset example**  
**Train**  
`training NL`: Persistently AP2 photograph AP1 while maintaining consistent visits to AP3.  
`Ground-truth LTL`: G F (AP1 &  AP2) &  G F AP3  
`Predicted LTL (Incorrect)`: G(AP2 & AP1) & G(AP3)  
`The guideline`: For statements involving "persistently" or "while maintaining," ensure the correct use of "globally eventually" (G F) for recurring conditions and logical conjunction (&) for simultaneous conditions, verifying that temporal operators are nested to reflect persistence and recurrence separately.  
**Inference**  
`test NL`: Repeatedly AP2 photograph AP1 while ensuring you also return to AP3 regularly.  
`Ground-truth LTL`: G F (AP2 & AP1) & G F AP3  
`Predicted LTL (Correct)`: G F (AP2 & AP1) & G F AP3  

