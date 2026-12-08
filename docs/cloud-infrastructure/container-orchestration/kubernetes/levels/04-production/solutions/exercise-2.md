# Solution: Calculate capacity and a disruption budget

150 / 200 = 75%. ceil(6 × 75 / 50) = 9. Nine Pods request 1800m CPU before other workloads. An extra surge Pod requests another 200m. A PDB with minAvailable: 4 can limit voluntary evictions; it does not prevent a Node failure or direct deletion. The real HPA also uses configured limits and scaling behavior.
