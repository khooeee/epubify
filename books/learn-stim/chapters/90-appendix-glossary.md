# Appendix A: Glossary and cheat sheet {.unnumbered}

## Glossary {.unnumbered}

**Bell pair.** Two qubits made by `H` then `CNOT`. Each alone is
random, but they always agree, in both the Z view and the X view.

**Bit flip.** An `X` error. It flips the Z view of a qubit.

**Boundary.** A special node in a matching graph. Errors that trip
only one detector connect that detector to the boundary.

**Clifford gates.** The family of gates that turn Pauli strings into
Pauli strings, such as `H`, `S`, `CNOT` and the Paulis. Stim
simulates only these.

**Collapse.** What measuring does to a superposition: the qubit takes
the value it reported and keeps it.

**Decoder.** A program that reads detection events and guesses what
errors happened, or at least whether the observable flipped.

**Depolarizing noise.** With probability `p`, a random Pauli error
strikes: `X`, `Y` or `Z`, each a third of the time.

**Detection event.** A detector that reads 1: something went wrong
nearby.

**Detector.** A set of measurements whose parity is always 0 when
nothing goes wrong.

**Detector error model.** A list of independent errors, each with a
probability and the detectors and observables it flips.

**Digitization.** Measuring parity checks forces small, continuous
errors to become either nothing or a full Pauli error.

**Distance.** The fewest errors that can change a code's stored value
without tripping any check.

**Entanglement.** A link between qubits that makes their results
agree in ways no hidden values can explain.

**Helper qubit.** A qubit used to measure a parity of data qubits.
Also called an ancilla or measure qubit.

**Lambda (Λ).** How much the logical error rate falls with each step
of two in distance.

**Logical error rate.** The fraction of shots where error correction
gets the stored value wrong.

**Logical qubit.** The protected qubit a code stores, spread across
many physical qubits.

**Measurement record.** All measurement results, in the order they
happened. `rec[-1]` is the latest.

**Observable.** The protected value in an experiment. If it flips
and the decoder doesn't notice, the memory failed.

**Parity.** Whether two or more values agree: even if they do, odd
if they don't.

**Pauli string.** One letter per qubit from `I`, `X`, `Y`, `Z` (Stim
writes `I` as `_`), with a sign. Used for both errors and stabilizers.

**Phase flip.** A `Z` error. It flips the X view of a qubit and is
invisible in the Z view.

**Physical qubit.** A real, noisy qubit in hardware.

**Repetition code.** Store a bit's Z value across a line of qubits
and check neighbouring parities. Catches bit flips only.

**Round.** One pass of all the checks in a code.

**Shot.** One run of a circuit.

**Stabilizer.** A Pauli string whose measurement has a certain
result. A state of n qubits made by Clifford gates has n of them.

**Superposition.** A state that is neither 0 nor 1 but can be undone,
like a qubit after one `H`.

**Surface code.** A grid of data qubits with alternating Z and X
checks between them. Catches both bit flips and phase flips.

**Syndrome.** The pattern of check results, used to find errors.

**Tableau.** Stim's packed table of stabilizers, which lets it
simulate Clifford circuits quickly.

**Threshold.** The noise level below which bigger codes get better,
and above which they get worse.

**X view, Z view.** The two questions you can ask a qubit, measured
with `MX` and `M`. When one answer is certain, the other is random.

## Circuit instructions {.unnumbered}

| Instruction | Meaning |
|---|---|
| `H 0` | Swap qubit 0's Z and X views |
| `X 0`, `Y 0`, `Z 0` | Pauli gates |
| `CNOT 0 1`, `CX 0 1` | Flip qubit 1 if qubit 0 is 1 |
| `M 0` | Measure in the Z view |
| `MX 0` | Measure in the X view |
| `MR 0` | Measure, then reset to 0 |
| `R 0` | Reset to 0 |
| `TICK` | End of a time step |
| `REPEAT n { ... }` | Repeat a block n times |
| `X_ERROR(p) 0` | Bit flip with probability p |
| `Z_ERROR(p) 0` | Phase flip with probability p |
| `DEPOLARIZE1(p) 0` | Random X, Y or Z with probability p |
| `DEPOLARIZE2(p) 0 1` | Random two-qubit Pauli error |
| `M(p) 0` | Measurement that lies with probability p |
| `DETECTOR rec[-1] rec[-3]` | Declare a detector |
| `OBSERVABLE_INCLUDE(0) rec[-1]` | Add to observable 0 |

## Python calls {.unnumbered}

| Call | Does |
|---|---|
| `stim.Circuit(text)` | Make a circuit |
| `a + b`, `a * n` | Join circuits, repeat a circuit |
| `c.compile_sampler(seed=1)` | Sampler for measurements |
| `c.compile_detector_sampler(seed=1)` | Sampler for detection events |
| `sampler.sample(n, separate_observables=True)` | Events and flips |
| `c.detector_error_model(decompose_errors=True)` | Error model |
| `c.shortest_graphlike_error()` | Shortest undetectable error |
| `c.diagram("timeline-text")` | Text drawing |
| `stim.Circuit.generated(name, ...)` | Standard code circuits |
| `stim.TableauSimulator()` | Step-by-step simulator |
| `sim.canonical_stabilizers()` | Current stabilizers |
| `stim.PauliString("XZ")` | A Pauli string |
| `p.commutes(q)`, `p.after(c)` | Clash test, push through gates |
| `pymatching.Matching.from_detector_error_model(dem)` | Decoder |
| `m.decode(events)`, `m.decode_batch(events)` | Predict flips |
| `sinter.collect(tasks=..., decoders=["pymatching"])` | Sweep |
