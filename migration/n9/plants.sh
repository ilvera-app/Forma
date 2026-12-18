AI=/c/Users/ilver/Desktop/AI; cd $AI
fm() { python - <<'P'
import ctypes
class MS(ctypes.Structure): _fields_=[('l',ctypes.c_ulong),('ml',ctypes.c_ulong),('tp',ctypes.c_ulonglong),('ap',ctypes.c_ulonglong),('a',ctypes.c_ulonglong),('b',ctypes.c_ulonglong),('c',ctypes.c_ulonglong),('d',ctypes.c_ulonglong),('e',ctypes.c_ulonglong)]
m=MS(); m.l=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); print(int(m.ap/2**30))
P
}
OUT=$AI/n9/out/hand_race.log; : > $OUT
run() { LIB=$1; NM=$2; TY=$3; RET=$4; P=$5
  F=$(fm); if [ "$F" -lt 3 ]; then echo "LOWMEM STOP $F before $P" >> $OUT; exit 3; fi
  S=$(date +%s)
  R=$(INV_SECS=800 EQ_TOTAL=300 RUN_SECS=600 EQ_MS2=60000 OMP_NUM_THREADS=2 timeout 2400 python n9/pv_glue_n9.py one 4 $LIB $NM $AI/pr4/hand/$P.rs "$TY" "$RET" 2>&1 | grep -E "P2RESULT|DISAGREE" | cut -c1-220)
  echo "$LIB/$NM $P secs=$(( $(date +%s)-S )) $R" >> $OUT; }
for P in vi_h1 vi_h2 vi_h3 vi_h4; do run percentile validateInput '["Vec<num>"]' 'Vec<str>' $P; done
for P in sd_h1 sd_h2 sd_h3 sd_h4; do run suncalc solarDayTransit '["date","num","Option<num>"]' num $P; done
for D in clone_alias loop_heap; do echo "DEMO $D" >> $OUT; python -c "
import sys; sys.path.insert(0,'n9'); import race; race.install(); sys.argv=['x']; exec(open('pr4/demo/$D.py').read())" 2>&1 | tail -4 >> $OUT; done
echo PLANTS_DONE >> $OUT
