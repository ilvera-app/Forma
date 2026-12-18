(set-logic ALL)
; benchmark generated from python API
(set-info :status unknown)
(declare-fun p0_0 () (_ FloatingPoint 11 53))
(assert
 (let (($x5171 (fp.lt p0_0 (_ +zero 11 53))))
(let (($x1938 (fp.isNaN p0_0)))
(let (($x4022 (not $x1938)))
(let (($x8754 (or $x1938 (and $x4022 (or $x5171 (and (not $x5171) (fp.lt (fp #b0 #b10000000101 #x9000000000000) p0_0)))))))
(let (($x8646 (fp.lt (fp #b0 #b10000000101 #x9000000000000) p0_0)))
(let (($x6540 (not $x8646)))
(let (($x4605 (not $x5171)))
(and $x4022 $x4605 $x6540 $x8754)))))))))
(check-sat)
