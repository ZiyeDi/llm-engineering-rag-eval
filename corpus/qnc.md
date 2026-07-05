# Quantum Neural Circuit Project

The Quantum Neural Circuit (QNC) project models rhythm-compatible neural interfaces and brain-inspired temporal computing hardware.

The circuit abstraction includes QST tunneling weight updates, QSM quantum conductance discharge, and stochastic conductive-channel generation and annihilation. These device behaviors are lifted into a circuit-level state-update process so the same simulator can support weight modulation, frequency adaptation, quantized pulse output, and theta-gamma phase-amplitude coupling (PAC) rhythm generation.

Engineering metrics used during system validation included node delay around 0.76 ms, gate crosstalk below 1 pA, frequency adaptation near 150/185 Hz, PSD slope, Fano factor, SVM AUC=0.514, and memory consolidation accuracy of 72.8 +/- 8.9%.

Implementation work included QSM device fabrication, electrical testing, data analysis, and Verilog-A stochastic compact-model implementation. The debugging loop used kinetic Monte Carlo methods to reproduce conductance steps and cycle-to-cycle variation, then calibrated model parameters for circuit-level simulation.

Publication anchor: Ziye Di, Xiaolong Ma, Shuiyuan Wang, Yina Wei, Jing Tian, Hanchuan Peng*, Peng Zhou*, "Quantum Neural Circuits Reproduce Biological Rhythm of Theta-Gamma Coupling." Nature, under revision. SCI Q1 TOP, IF=56.1. Co-first author.

