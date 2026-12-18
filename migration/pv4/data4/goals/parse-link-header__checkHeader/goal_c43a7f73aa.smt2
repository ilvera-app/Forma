(set-logic ALL)
; benchmark generated from python API
(set-info :status unknown)
(declare-fun p0 () (Seq (_ BitVec 16)))
(assert
 (let ((?x22 (seq.len p0)))
 (< ?x22 4294967296)))
(assert
 (let ((?x22 (seq.len p0)))
(let (($x439580 (= ?x22 0)))
(let ((?x27 ((_ int_to_bv 64) ?x22)))
(let ((?x28 ((_ to_fp 11 53) roundNearestTiesToEven ?x27)))
(let (($x255629 (fp.lt (fp #b0 #b10000001001 #xf400000000000) ?x28)))
(let (($x340903 (not $x255629)))
(let (($x49416 (<= ?x22 0)))
(let (($x233273 (not $x49416)))
(and $x233273 $x340903 $x439580))))))))))
(check-sat)
