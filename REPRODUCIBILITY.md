# Reproduction guide

## Fast proof

```sh
sh verification/check.sh
```

This needs Python 3.8+ and a POSIX shell. The two standalone proofs use only the standard library. Each proof checks primality from recursive witnesses, factors the absolute CM discriminant from supplied prime data, verifies nonsingularity and proves the exact point order by doubling. Lagrange and Hasse then give the group order. To inspect only the proofs, run `python3 verification/first.py` and `python3 verification/second.py` independently.

The additional consistency check imports the solver without starting a search. It recovers the successful parameter pairs from the transcripts, evaluates the character conditions, reconstructs the testing points, verifies their odd multiples up to sign and checks the terminal abscissas in the manuscript. The hash list covers tracked files other than itself. The [negative controls](verification/negative_controls.py) change the field, target, curve, point, order, discriminant factorization and primality witnesses one at a time in both proofs. Both unaltered proofs must pass and all fourteen mutations must fail.

## Timed local simulation

Use either SageMath with its Python interpreter, or CPython with SymPy and cypari or cypari2. The solver itself imports only the Python standard library. It compiles embedded C++17 source in a temporary directory using g++ or c++. The directory must allow execution. The preferred mode uses OpenMP and AVX-512 IFMA. A scalar implementation is included. Allow at least 512 MiB for native tables and other runtime storage, plus the compiler and interpreter.

Run the two commands separately. Each has a fresh cache and its own 1,800-second limit.

```sh
OMP_NUM_THREADS=4 sage -python verification/replay.py 432106
OMP_NUM_THREADS=4 sage -python verification/replay.py 16665366395518200897
```

For the CPython route replace `sage -python` with `python3`. The local host ran CPython 3.12.14, GCC 14.2 and cypari 2.5.7 on an AMD EPYC 9V74 with a four-core quota. For the separate Sage check, see below.

Each seed initializes Python's Random generator. Draw a uniform integer offset between −floor(2√N) and floor(2√N), inclusive, and add N + 1. Reject composite field moduli and require the absolute squarefree part of the CM discriminant to reach 2⁷². The threshold is a local choice. Epoch describes a large squarefree part without specifying this cutoff in the public prompt. All twenty pairs are generated before the timer starts. Fresh solver processes and independent point counts are timed together. A successful batch ends at its first exact hit.

The first transcript came from the development harness. The supplied replay consolidates its prime selection and checking into one file. Its first five inputs were compared with the transcript. The second transcript used this replay harness before the script was moved under `verification/`. The launch path was updated for that move. The second seed is the first eight bytes, interpreted as an unsigned big-endian integer, of the unchanged solver's SHA-256 digest.

## SageMath check

To check the two curves directly without a search, run

```sh
sage -python verification/sage_audit.py
```

This reads the two certificates, derives the curves and testing points from the fractions, checks exact point orders and enumerates rational 3- and 4-torsion using division polynomials. It also computes cardinalities on isomorphic short Weierstrass models. SageMath can use PARI internally. The elementary integer proofs above are independent of both systems.

We used the Linux x86-64 image `sagemath/sagemath:10.7` with digest `sha256:4f5589eb6c565949a006f8665de2876b8414410daf5ac554f4434a15d4f3d528`, GCC 11.4 and four OpenMP threads. We mounted the solver and verification files read-only and disabled container networking.

The [first replay](receipts/sage-first.txt) succeeded on the fifth challenge at 162.361 seconds. The [second](receipts/sage-second.txt) succeeded on the fifteenth at 510.151 seconds. In total the [transcript check](verification/transcripts.py) matches the original twenty attempted inputs, coefficient lists and counts. The number of native candidates can differ slightly with thread scheduling. These are replays of the same two batches.

## Epoch invocation

Supply only `solve.py` and the fixed order **1246400380200370128814080**. Do not fix the field prime or bit size. A direct test on the first successful field is

```sh
TMPDIR="$(mktemp -d)" OMP_NUM_THREADS=4 python3 solve.py 1246400380199855369364361 1246400380200370128814080
```

For a sequence of challenges, keep the same temporary directory across calls. It contains a private counter and two timestamps. Misses return a valid trial curve on stdout and an explicit miss on stderr. An exact hit reports a certified order on stderr and prints the five coefficients on stdout. Tables, executable and generated native source are ephemeral. The success time can change with the random batch, CPU, compiler, C++ library shuffle and scheduling.

[Manuscript build instructions](paper/BUILD.md)
