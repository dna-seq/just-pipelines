# Run log

One entry per run, newest first. Kept by the runner.

## 2026-12-31 — simulated test of `ends` with the strand check of eCLIP that counts each base once: passed

Commit `70cf8b9`, job 7064425, stage `first`, 8 cores, 4 min 2 s, 1.2 GB of memory at most. All 35 steps ran, and all checks against the known truth passed.

- The share on the strand of the gene is 1 in all three eCLIP libraries of the test (expected 0.99 to 1).
- **Not tested here: what the change is for.** The simulated crosslinks all lie on the right strand, so counting each base once or by its reads gives the same share. A real library with a few very strong places on the other strand, such as NSUN2 in K562, ENCSR081JYH, was not run again. The stage `inputs` was not run either.

## 2026-12-30 — eCLIP for KronGenome, the other 243 experiments, all finished: 94 to 99 % of ENCODE's places in all but four, and where more are missing they are mostly mistakes of ENCODE or reads that it has not published

<a id="eclip-krongenome-rest"></a>
`ends` at `505e89c`, one run for each experiment, 8 cores, from the shared list; with the linkers cut and without the filter for low base quality. Compared with ENCODE's BAM files on chromosome 1. TARDBP, ENCSR584TCR, is in [the entry of 27 December](#eclip-2015); rows are added as experiments finish.

| Experiment | Crosslinks counted, replicates 1 and 2 | Input | Copies by the barcode | On the strand of the gene | ENCODE's places that we have | Our places that ENCODE has | Correlation, lowest and highest | Motif within 10 bases, places with 3 or more (input) | Replicates agree, `replicates_agree` of `check_run.py` |
|---|---|---|---|---|---|---|---|---|---|
| RBFOX2, K562, ENCSR756CKJ | 17.1 M, 9.6 M | 17.5 M | 14 %, 25 % | 98 %, 98 % | 99 to 99 % | 87 to 90 % | 0.57 to 0.99 | GCATG: 8 % (1 %) | 0.962 |
| QKI, K562, ENCSR366YOG | 2.6 M, 6.3 M | 20.5 M | 92 %, 68 % | 98 %, 98 % | 99 to 99 % | 91 to 92 % | 0.62 to 0.95 | ACTAA: 17 % (2 %) | 0.980 |
| PUM2, K562, ENCSR661ICQ | 2.5 M, 6.3 M | 27.2 M | 77 %, 47 % | 98 %, 97 % | 98 to 99 % | 88 to 88 % | 0.77 to 0.95 | TGTA: 32 % (10 %) | 0.916 |
| PTBP1, K562, ENCSR981WKN | 4.4 M, 7.2 M | 18.6 M | 2 %, 3 % | 98 %, 97 % | 98 to 99 % | 88 to 89 % | 0.93 to 0.97 | TTCTT: 20 % (6 %) | 0.988 |
| HNRNPL, HepG2, ENCSR724RDN | 16.5 M, 11.7 M | 22.5 M | 9 %, 11 % | 97 %, 98 % | 97 to 98 % | 84 to 86 % | 0.75 to 0.90 | ACACA: 30 % (1 %) | 0.825 |
| HNRNPU, adrenal gland, ENCSR368GER | 9.5 M, 9.8 M | 20.0 M | 7 %, 35 % | 98 %, 98 % | 98 to 98 % | 85 to 88 % | 0.37 to 0.43 | no motif | 0.993 |
| EEF2, K562, ENCSR004VIR | 10.1 M, 10.0 M | 16.9 M | 39 %, 54 % | 92 %, 95 % | 97 to 97 % | 86 to 89 % | 0.44 to 0.91 | no motif | 0.890 |
| RPS6, K562, ENCSR100ARZ | 9.5 M, 7.5 M | 7.6 M | 26 %, 24 % | 96 %, 97 % | 96 to 97 % | 92 to 94 % | 0.45 to 0.87 | no motif | 0.980 |
| RNF187, K562, ENCSR153STI | 11.0 M, 11.5 M | 10.5 M | 26 %, 19 % | 96 %, 96 % | 98 to 98 % | 89 to 90 % | 0.06 to 0.94 | no motif | 0.898 |
| MORC2, K562, ENCSR168VUE | 11.1 M, 10.6 M | 12.3 M | 25 %, 24 % | 95 %, 96 % | 98 to 99 % | 90 to 91 % | 0.83 to 0.88 | no motif | 0.989 |
| RYBP, K562, ENCSR179MPN | 12.9 M, 11.8 M | 14.7 M | 27 %, 30 % | 96 %, 96 % | 98 to 98 % | 86 to 89 % | 0.06 to 0.83 | no motif | 0.868 |
| APEX1, K562, ENCSR256NCI | 13.5 M, 14.8 M | 18.3 M | 46 %, 44 % | 90 %, 95 % | 98 to 98 % | 85 to 90 % | 0.93 to 0.96 | no motif | 0.897 |
| DDX1, K562, ENCSR293FWY | 8.3 M, 9.0 M | 13.3 M | 42 %, 32 % | 96 %, 97 % | 98 to 98 % | 93 to 94 % | 0.49 to 0.97 | no motif | 0.982 |
| SRSF9, K562, ENCSR381VNR | 11.7 M, 9.2 M | 16.5 M | 23 %, 24 % | 92 %, 88 % | 96 to 97 % | 87 to 89 % | 0.66 to 0.86 | no motif | 0.924 |
| EIF4E, K562, ENCSR391BBA | 11.2 M, 14.9 M | 15.8 M | 24 %, 23 % | 95 %, 96 % | 95 to 97 % | 88 to 90 % | 0.54 to 0.90 | no motif | 0.957 |
| ELAC2, K562, ENCSR440MSY | 15.9 M, 13.5 M | 17.5 M | 25 %, 23 % | 97 %, 96 % | 98 to 98 % | 90 to 92 % | 0.46 to 1.00 | no motif | 0.996 |
| MBNL1, K562, ENCSR497XZI | 15.4 M, 16.3 M | 22.9 M | 19 %, 11 % | 96 %, 96 % | 95 to 97 % | 72 to 86 % | 0.33 to 0.99 | no motif | 0.961 |
| SLTM, K562, ENCSR000SSH | 6.2 M, 7.0 M | 12.9 M | 35 %, 38 % | 94 %, 95 % | 98 to 99 % | 89 to 91 % | 0.60 to 0.99 | no motif | 0.965 |
| FKBP4, HepG2, ENCSR018ZUE | 3.3 M, 5.2 M | 9.2 M | 54 %, 30 % | 97 %, 97 % | 98 to 99 % | 91 to 92 % | 0.31 to 0.80 | no motif | 0.953 |
| EIF3G, K562, ENCSR023PKW | 2.8 M, 8.4 M | 7.2 M | 48 %, 33 % | 98 %, 98 % | 98 to 98 % | 84 to 88 % | 0.42 to 0.97 | no motif | 0.824 |
| SBDS, K562, ENCSR059CWF | 6.0 M, 4.1 M | 9.4 M | 10 %, 10 % | 97 %, 96 % | 98 to 98 % | 80 to 83 % | 0.76 to 0.91 | no motif | 0.852 |
| DDX43, K562, ENCSR008MQM | 12.6 M, 12.9 M | 18.0 M | 11 %, 20 % | 97 %, 97 % | 86 to 95 % | 63 to 79 % | 0.26 to 0.83 | no motif | 0.980 |
| ELAVL1, K562, ENCSR090LNQ | 23.5 M, 19.3 M | 16.4 M | 3 %, 4 % | 98 %, 98 % | 92 to 96 % | 71 to 82 % | 0.95 to 0.97 | no motif | 0.978 |
| FXR1, K562, ENCSR248TXP | 12.4 M, 13.4 M | 12.7 M | 30 %, 31 % | 97 %, 96 % | 94 to 95 % | 67 to 75 % | 0.17 to 0.79 | no motif | 0.906 |
| NSUN2, HepG2, ENCSR379GZS | 5.3 M, 6.8 M | 39.9 M | 23 %, 29 % | 93 %, 95 % | 98 to 98 % | 87 to 88 % | 0.44 to 0.94 | no motif | 0.856 |
| GARS, K562, ENCSR448GXJ | 9.0 M, 15.3 M | 18.5 M | 51 %, 37 % | 91 %, 93 % | 94 to 95 % | 76 to 81 % | 0.25 to 0.66 | no motif | 0.957 |
| METTL1, K562, ENCSR498DQS | 15.1 M, 15.6 M | 18.2 M | 21 %, 16 % | 96 %, 96 % | 98 to 98 % | 91 to 91 % | 0.80 to 0.97 | no motif | 0.984 |
| EXOSC10, K562, ENCSR521GON | 12.0 M, 7.1 M | 16.2 M | 28 %, 23 % | 96 %, 95 % | 93 to 93 % | 71 to 74 % | 0.19 to 0.85 | no motif | 0.997 |
| FMR1, K562, ENCSR554UVB | 9.7 M, 12.8 M | 21.4 M | 33 %, 26 % | 95 %, 98 % | 98 to 98 % | 90 to 95 % | 0.49 to 0.96 | no motif | 0.906 |
| DDX47, K562, ENCSR631HUN | 12.7 M, 13.8 M | 9.2 M | 23 %, 22 % | 96 %, 96 % | 97 to 97 % | 83 to 87 % | 0.74 to 0.91 | no motif | 0.945 |
| TARDBP, K562, ENCSR720BJU | 10.9 M, 11.8 M | 21.8 M | 45 %, 25 % | 94 %, 96 % | 94 to 96 % | 82 to 86 % | 0.64 to 1.00 | TGTGT: 52 % (1 %) | 0.952 |
| ADAT1, K562, ENCSR750YOM | 7.5 M, 11.0 M | 18.1 M | 38 %, 36 % | 94 %, 95 % | 98 to 98 % | 86 to 88 % | 0.43 to 0.93 | no motif | 0.964 |
| FXR2, K562, ENCSR767OEY | 11.9 M, 9.6 M | 14.1 M | 33 %, 38 % | 98 %, 97 % | 96 to 96 % | 93 to 94 % | 0.63 to 1.00 | no motif | 0.822 |
| RPS10, K562, ENCSR937RSF | 11.7 M, 11.7 M | 15.8 M | 18 %, 24 % | 98 %, 96 % | 96 to 98 % | 84 to 86 % | 0.30 to 0.79 | no motif | 0.781 |
| PHF6, K562, ENCSR001KKZ | 17.8 M, 11.9 M | 20.3 M | 33 %, 47 % | 98 %, 97 % | 97 to 98 % | 85 to 90 % | 0.66 to 0.90 | no motif | 0.985 |
| NOLC1, K562, ENCSR001VAC | 9.9 M, 11.5 M | 17.8 M | 34 %, 14 % | 97 %, 98 % | 98 to 99 % | 89 to 89 % | 0.54 to 0.75 | no motif | 0.995 |
| FAM120A, K562, ENCSR006OEQ | 3.8 M, 7.7 M | 15.3 M | 60 %, 32 % | 98 %, 97 % | 98 to 99 % | 90 to 91 % | 0.80 to 0.96 | no motif | 0.972 |
| EXOSC5, K562, ENCSR013CTQ | 11.7 M, 12.3 M | 17.3 M | 17 %, 14 % | 98 %, 98 % | 99 to 99 % | 82 to 85 % | 0.45 to 0.91 | no motif | 0.998 |
| NCBP2, HepG2, ENCSR018RVZ | 8.3 M, 7.6 M | 18.6 M | 53 %, 70 % | 98 %, 98 % | 98 to 98 % | 88 to 89 % | 0.83 to 0.96 | no motif | 0.949 |
| AQR, HepG2, ENCSR018WPY | 6.7 M, 6.0 M | 13.0 M | 32 %, 60 % | 99 %, 99 % | 98 to 98 % | 85 to 91 % | 0.93 to 0.98 | no motif | 0.978 |
| LSM11, K562, ENCSR022BVV | 5.7 M, 10.3 M | 15.2 M | 56 %, 28 % | 98 %, 97 % | 98 to 99 % | 87 to 88 % | 0.84 to 0.99 | no motif | 0.914 |
| FASTKD2, HepG2, ENCSR023UHL | 15.0 M, 9.6 M | 28.1 M | 30 %, 28 % | 94 %, 91 % | 98 to 99 % | 89 to 92 % | 0.76 to 0.98 | no motif | 0.981 |
| WRN, K562, ENCSR038JME | 4.6 M, 3.8 M | 19.4 M | 57 %, 56 % | 94 %, 93 % | 98 to 98 % | 89 to 89 % | 0.62 to 0.73 | no motif | 0.955 |
| DDX21, K562, ENCSR040QLV | 12.8 M, 8.4 M | 8.3 M | 44 %, 54 % | 97 %, 95 % | 98 to 98 % | 85 to 91 % | 0.57 to 0.89 | no motif | 0.880 |
| EIF3D, HepG2, ENCSR041NUV | 18.0 M, 16.4 M | 23.9 M | 19 %, 27 % | 98 %, 98 % | 99 to 99 % | 89 to 90 % | 0.44 to 0.95 | no motif | 0.982 |
| CPEB4, K562, ENCSR046JHH | 2.8 M, 2.8 M | 21.9 M | 68 %, 80 % | 98 %, 97 % | 98 to 98 % | 86 to 87 % | 0.49 to 0.70 | no motif | 0.928 |
| SDAD1, HepG2, ENCSR050BDZ | 14.9 M, 12.4 M | 17.0 M | 16 %, 30 % | 98 %, 98 % | 98 to 98 % | 92 to 93 % | 0.61 to 0.78 | no motif | 0.952 |
| TIA1, K562, ENCSR057DWB | 11.1 M, 12.6 M | 27.7 M | 32 %, 30 % | 98 %, 98 % | 99 to 99 % | 92 to 92 % | 0.61 to 0.85 | no motif | 0.995 |
| SND1, HepG2, ENCSR061EVO | 8.0 M, 6.9 M | 11.9 M | 24 %, 37 % | 99 %, 99 % | 98 to 98 % | 89 to 91 % | 0.94 to 0.99 | no motif | 0.933 |
| DGCR8, HepG2, ENCSR061SZV | 11.3 M, 8.2 M | 11.0 M | 8 %, 5 % | 98 %, 97 % | 98 to 99 % | 84 to 87 % | 0.73 to 0.93 | no motif | 0.977 |
| IGF2BP2, K562, ENCSR062NNB | 6.1 M, 7.3 M | 7.9 M | 19 %, 19 % | 99 %, 98 % | 98 to 99 % | 94 to 94 % | 0.96 to 0.99 | no motif | 0.905 |
| FUS, K562, ENCSR069EVH | 24.1 M, 20.8 M | 20.8 M | 18 %, 17 % | 97 %, 97 % | 97 to 98 % | 88 to 91 % | 0.10 to 0.92 | no motif | 0.994 |
| NSUN2, K562, ENCSR081JYH | 9.3 M, 5.0 M | 15.3 M | 33 %, 48 % | 80 %, 77 % | 98 to 98 % | 86 to 87 % | 1.00 to 1.00 | no motif | 0.914 |
| WDR43, HepG2, ENCSR085JPB | 9.8 M, 11.5 M | 6.8 M | 48 %, 38 % | 98 %, 98 % | 99 to 99 % | 87 to 89 % | 0.65 to 0.84 | no motif | 0.988 |
| ABCF1, K562, ENCSR089BXO | 14.8 M, 15.3 M | 19.9 M | 13 %, 10 % | 98 %, 98 % | 98 to 98 % | 87 to 90 % | 0.42 to 0.72 | no motif | 0.931 |
| PPIG, HepG2, ENCSR097NEE | 15.5 M, 11.5 M | 21.8 M | 34 %, 44 % | 99 %, 99 % | 97 to 98 % | 89 to 91 % | 0.54 to 0.74 | no motif | 0.985 |
| RPS3, K562, ENCSR120EAR | 18.2 M, 13.4 M | 22.0 M | 18 %, 16 % | 96 %, 96 % | 98 to 99 % | 90 to 91 % | 0.36 to 0.94 | no motif | 0.945 |
| SERBP1, K562, ENCSR121GQH | 16.3 M, 10.4 M | 15.9 M | 12 %, 7 % | 96 %, 94 % | 96 to 97 % | 80 to 89 % | 0.30 to 0.52 | no motif | 0.659 |
| PRPF8, HepG2, ENCSR121NVA | 9.2 M, 9.6 M | 16.4 M | 13 %, 18 % | 99 %, 99 % | 99 to 99 % | 92 to 93 % | 0.79 to 0.96 | no motif | 0.856 |
| SND1, K562, ENCSR128VXC | 12.9 M, 11.6 M | 13.9 M | 35 %, 32 % | 98 %, 98 % | 99 to 99 % | 91 to 91 % | 0.82 to 0.92 | no motif | 0.965 |
| SF3B1, K562, ENCSR133QEA | 1.1 M, 0.9 M | 26.7 M | 94 %, 95 % | 98 %, 97 % | 97 to 98 % | 85 to 87 % | 0.59 to 0.82 | no motif | 0.194 |
| LSM11, HepG2, ENCSR135VMS | 11.8 M, 8.4 M | 19.6 M | 39 %, 51 % | 98 %, 98 % | 99 to 99 % | 90 to 91 % | 0.73 to 0.99 | no motif | 0.957 |
| DDX6, HepG2, ENCSR141OIM | 4.0 M, 2.0 M | 20.2 M | 67 %, 81 % | 98 %, 98 % | 96 to 98 % | 83 to 90 % | 0.57 to 0.74 | no motif | 0.870 |
| DDX51, K562, ENCSR145NLR | 10.5 M, 7.7 M | 17.0 M | 50 %, 51 % | 98 %, 97 % | 97 to 98 % | 83 to 88 % | 0.37 to 0.90 | no motif | 0.975 |
| DDX52, K562, ENCSR154CSN | 10.6 M, 10.9 M | 23.4 M | 52 %, 26 % | 98 %, 97 % | 97 to 98 % | 83 to 88 % | 0.33 to 0.94 | no motif | 0.980 |
| AKAP1, K562, ENCSR177QQY | 4.8 M, 8.5 M | 20.5 M | 52 %, 43 % | 97 %, 97 % | 97 to 97 % | 84 to 87 % | 0.52 to 0.73 | no motif | 0.977 |
| ZC3H8, K562, ENCSR181NRW | 2.5 M, 4.6 M | 15.1 M | 79 %, 76 % | 97 %, 98 % | 97 to 98 % | 86 to 89 % | 0.72 to 0.99 | no motif | 0.685 |
| NOLC1, HepG2, ENCSR194HZU | 19.2 M, 18.1 M | 23.5 M | 16 %, 18 % | 99 %, 99 % | 98 to 99 % | 89 to 89 % | 0.92 to 1.00 | no motif | 0.936 |
| RBM15, K562, ENCSR196INN | 6.5 M, 11.6 M | 13.0 M | 38 %, 23 % | 98 %, 97 % | 98 to 98 % | 87 to 88 % | 0.45 to 0.98 | no motif | 0.998 |
| PPIL4, K562, ENCSR197INS | 13.0 M, 11.9 M | 14.4 M | 31 %, 18 % | 97 %, 98 % | 99 to 99 % | 90 to 90 % | 0.68 to 0.89 | no motif | 0.996 |
| MTPAP, K562, ENCSR200DKE | 22.2 M, 13.9 M | 20.6 M | 40 %, 33 % | 98 %, 98 % | 99 to 99 % | 91 to 92 % | 0.59 to 0.94 | no motif | 0.996 |
| U2AF2, HepG2, ENCSR202BFN | 8.9 M, 6.5 M | 15.9 M | 3 %, 3 % | 99 %, 98 % | 99 to 99 % | 90 to 94 % | 0.87 to 0.93 | no motif | 0.985 |
| WDR3, K562, ENCSR202HKN | 4.8 M, 4.6 M | 15.2 M | 74 %, 69 % | 98 %, 98 % | 97 to 98 % | 86 to 88 % | 0.36 to 0.92 | no motif | 0.893 |
| AKAP8L, K562, ENCSR206RXT | 11.1 M, 6.6 M | 16.7 M | 56 %, 55 % | 98 %, 96 % | 98 to 98 % | 89 to 89 % | 0.29 to 0.87 | no motif | 0.899 |
| DDX59, HepG2, ENCSR214BZA | 10.4 M, 6.7 M | 18.3 M | 45 %, 47 % | 97 %, 97 % | 99 to 99 % | 88 to 88 % | 0.49 to 0.76 | no motif | 0.993 |
| FXR2, K562, ENCSR224QWC | 4.8 M, 5.8 M | 9.3 M | 29 %, 29 % | 99 %, 98 % | 98 to 98 % | 91 to 92 % | 0.89 to 0.99 | no motif | 0.781 |
| GEMIN5, K562, ENCSR238CLX | 15.9 M, 8.6 M | 25.3 M | 17 %, 38 % | 98 %, 97 % | 97 to 98 % | 84 to 90 % | 0.27 to 0.97 | no motif | 0.976 |
| HNRNPU, HepG2, ENCSR240MVJ | 10.1 M, 9.2 M | 13.0 M | 5 %, 5 % | 97 %, 98 % | 99 to 99 % | 88 to 92 % | 0.58 to 0.75 | no motif | 0.985 |
| PCBP1, HepG2, ENCSR256CHX | 11.8 M, 8.8 M | 11.4 M | 7 %, 10 % | 98 %, 98 % | 96 to 97 % | 82 to 90 % | 0.46 to 0.81 | no motif | 0.956 |
| XRCC6, K562, ENCSR258QKO | 14.9 M, 11.8 M | 22.9 M | 49 %, 55 % | 98 %, 98 % | 98 to 98 % | 89 to 89 % | 0.63 to 0.78 | no motif | 0.997 |
| GTF2F1, HepG2, ENCSR265ZIS | 9.2 M, 8.8 M | 13.0 M | 8 %, 5 % | 97 %, 97 % | 98 to 99 % | 86 to 86 % | 0.47 to 0.84 | no motif | 0.954 |
| SF3B4, K562, ENCSR267OLV | 6.7 M, 10.6 M | 18.1 M | 67 %, 38 % | 99 %, 99 % | 98 to 98 % | 92 to 93 % | 0.73 to 0.97 | no motif | 0.989 |
| HNRNPM, HepG2, ENCSR267UCX | 8.0 M, 5.0 M | 10.4 M | 4 %, 5 % | 99 %, 97 % | 98 to 99 % | 86 to 88 % | 0.76 to 1.00 | no motif | 0.934 |
| RPS11, K562, ENCSR269AJF | 14.3 M, 14.7 M | 18.2 M | 18 %, 19 % | 96 %, 96 % | 98 to 98 % | 84 to 87 % | 0.59 to 0.90 | no motif | 0.924 |
| NKRF, HepG2, ENCSR277DEO | 19.1 M, 21.7 M | 21.6 M | 29 %, 23 % | 97 %, 97 % | 98 to 99 % | 88 to 90 % | 0.42 to 0.96 | no motif | 0.951 |
| SF3B4, HepG2, ENCSR279UJF | 4.2 M, 3.9 M | 8.2 M | 42 %, 40 % | 98 %, 98 % | 99 to 99 % | 93 to 95 % | 0.91 to 0.94 | no motif | 0.917 |
| MATR3, HepG2, ENCSR290VLT | 9.0 M, 6.7 M | 14.6 M | 2 %, 18 % | 98 %, 98 % | 96 to 98 % | 77 to 84 % | 0.24 to 0.63 | no motif | 0.939 |
| PUS1, K562, ENCSR291XPT | 1.8 M, 8.2 M | 20.8 M | 76 %, 67 % | 98 %, 98 % | 99 to 99 % | 89 to 91 % | 0.56 to 0.94 | no motif | 0.863 |
| RBM22, K562, ENCSR295OKT | 2.8 M, 2.9 M | 8.6 M | 27 %, 21 % | 97 %, 97 % | 99 to 99 % | 91 to 92 % | 0.74 to 0.87 | no motif | 0.948 |
| DKC1, HepG2, ENCSR301TFY | 16.4 M, 19.7 M | 29.3 M | 11 %, 11 % | 99 %, 99 % | 97 to 98 % | 89 to 91 % | 0.52 to 1.00 | no motif | 0.793 |
| GNL3, K562, ENCSR301UQM | 4.2 M, 6.0 M | 21.1 M | 31 %, 57 % | 95 %, 97 % | 99 to 99 % | 89 to 91 % | 0.49 to 0.91 | no motif | 0.942 |
| METAP2, K562, ENCSR303OQD | 9.1 M, 8.8 M | 13.9 M | 43 %, 61 % | 98 %, 98 % | 98 to 98 % | 92 to 92 % | 0.53 to 0.90 | no motif | 0.990 |
| EIF4G2, K562, ENCSR307YIW | 4.4 M, 4.8 M | 14.6 M | 41 %, 55 % | 98 %, 97 % | 98 to 98 % | 93 to 94 % | 0.90 to 1.00 | no motif | 0.963 |
| PUM1, K562, ENCSR308YNT | 8.6 M, 13.4 M | 18.9 M | 35 %, 18 % | 98 %, 98 % | 97 to 98 % | 89 to 91 % | 0.87 to 0.94 | no motif | 0.969 |
| TRA2A, HepG2, ENCSR314UMJ | 2.4 M, 3.9 M | 5.5 M | 17 %, 13 % | 98 %, 98 % | 99 to 99 % | 92 to 94 % | 0.48 to 0.93 | no motif | 0.927 |
| TIAL1, HepG2, ENCSR322HHA | 4.4 M, 3.6 M | 8.2 M | 11 %, 29 % | 98 %, 98 % | 97 to 97 % | 83 to 88 % | 0.94 to 0.99 | no motif | 0.964 |
| U2AF1, HepG2, ENCSR328LLU | 12.1 M, 9.6 M | 11.9 M | 16 %, 15 % | 98 %, 98 % | 99 to 99 % | 91 to 93 % | 0.59 to 0.86 | no motif | 0.986 |
| SF3A3, HepG2, ENCSR331MIC | 7.5 M, 6.0 M | 21.2 M | 10 %, 7 % | 98 %, 97 % | 98 to 99 % | 84 to 87 % | 0.62 to 1.00 | no motif | 0.969 |
| FMR1, K562, ENCSR331VNX | 4.5 M, 4.3 M | 8.6 M | 41 %, 51 % | 98 %, 97 % | 98 to 98 % | 90 to 92 % | 0.88 to 0.98 | no motif | 0.858 |
| SAFB, HepG2, ENCSR337XGI | 14.8 M, 16.2 M | 18.7 M | 7 %, 6 % | 97 %, 97 % | 98 to 98 % | 90 to 91 % | 0.48 to 0.74 | no motif | 0.999 |
| PCBP2, HepG2, ENCSR339FUY | 7.1 M, 4.2 M | 13.9 M | 2 %, 2 % | 98 %, 97 % | 99 to 99 % | 90 to 91 % | 0.92 to 0.99 | no motif | 0.861 |
| SLTM, HepG2, ENCSR351PVI | 3.0 M, 6.8 M | 12.6 M | 57 %, 24 % | 95 %, 96 % | 98 to 99 % | 85 to 93 % | 0.39 to 0.98 | no motif | 0.820 |
| SRSF7, K562, ENCSR468FSW | 3.3 M, 6.7 M | 6.3 M | 3 %, 4 % | 98 %, 97 % | 98 to 98 % | 91 to 91 % | 0.74 to 1.00 | no motif | 0.965 |
| WDR43, K562, ENCSR349CMI | 5.3 M, 8.1 M | 14.8 M | 70 %, 58 % | 97 %, 97 % | 98 to 98 % | 90 to 91 % | 0.50 to 0.87 | no motif | 0.906 |
| UCHL5, K562, ENCSR349KMG | 13.8 M, 21.4 M | 25.9 M | 50 %, 57 % | 98 %, 98 % | 99 to 99 % | 93 to 93 % | 0.88 to 0.95 | no motif | 0.998 |
| SSB, HepG2, ENCSR352STY | 33.1 M, 29.0 M | 21.3 M | 15 %, 17 % | 98 %, 99 % | 98 to 98 % | 89 to 89 % | 0.56 to 0.74 | no motif | 0.989 |
| SSB, K562, ENCSR356MSW | 12.3 M, 12.1 M | 20.5 M | 11 %, 12 % | 98 %, 98 % | 97 to 97 % | 84 to 87 % | 0.62 to 0.95 | no motif | 0.969 |
| AKAP1, HepG2, ENCSR356ZMO | 8.1 M, 7.9 M | 9.8 M | 37 %, 33 % | 98 %, 98 % | 98 to 98 % | 88 to 89 % | 0.84 to 0.92 | no motif | 0.987 |
| NIP7, HepG2, ENCSR361OCV | 22.6 M, 20.4 M | 24.1 M | 6 %, 6 % | 98 %, 98 % | 98 to 98 % | 87 to 89 % | 0.56 to 0.99 | no motif | 0.924 |
| TRA2A, K562, ENCSR365NVO | 10.0 M, 8.0 M | 9.6 M | 28 %, 24 % | 98 %, 97 % | 99 to 99 % | 92 to 93 % | 0.61 to 0.98 | no motif | 0.936 |
| KHSRP, HepG2, ENCSR366DGX | 15.4 M, 18.4 M | 23.4 M | 5 %, 6 % | 99 %, 99 % | 99 to 99 % | 88 to 89 % | 0.58 to 0.74 | no motif | 0.991 |
| SMNDC1, HepG2, ENCSR373ODC | 4.4 M, 5.2 M | 12.9 M | 5 %, 13 % | 98 %, 98 % | 98 to 98 % | 88 to 88 % | 0.83 to 0.99 | no motif | 0.847 |
| PTBP1, HepG2, ENCSR384KAN | 14.6 M, 11.2 M | 14.5 M | 8 %, 18 % | 98 %, 98 % | 97 to 98 % | 84 to 89 % | 0.91 to 0.98 | TTCTT: 24 % (5 %) | 0.987 |
| CSTF2, HepG2, ENCSR384MWO | 11.9 M, 18.0 M | 7.8 M | 12 %, 8 % | 96 %, 96 % | 99 to 99 % | 91 to 92 % | 0.50 to 0.96 | no motif | 0.965 |
| SUB1, HepG2, ENCSR406OOZ | 2.8 M, 2.5 M | 19.0 M | 86 %, 80 % | 98 %, 98 % | 97 to 98 % | 85 to 90 % | 0.94 to 0.98 | no motif | 0.929 |
| HNRNPM, K562, ENCSR412NOW | 6.7 M, 6.0 M | 8.3 M | 14 %, 14 % | 97 %, 98 % | 99 to 99 % | 85 to 89 % | 0.95 to 1.00 | no motif | 0.835 |
| SRSF1, K562, ENCSR432XUP | 5.5 M, 9.4 M | 11.1 M | 18 %, 23 % | 97 %, 98 % | 98 to 98 % | 91 to 91 % | 0.69 to 0.88 | no motif | 0.974 |
| KHSRP, K562, ENCSR438GZQ | 17.8 M, 18.7 M | 19.6 M | 5 %, 3 % | 99 %, 99 % | 99 to 99 % | 92 to 93 % | 0.92 to 0.97 | no motif | 0.992 |
| ILF3, K562, ENCSR438KWZ | 11.9 M, 11.2 M | 13.0 M | 7 %, 10 % | 95 %, 96 % | 99 to 99 % | 88 to 89 % | 0.77 to 0.96 | no motif | 0.988 |
| MATR3, K562, ENCSR440SUX | 4.4 M, 6.1 M | 7.9 M | 4 %, 8 % | 98 %, 98 % | 97 to 97 % | 79 to 83 % | 0.38 to 0.52 | no motif | 0.993 |
| UPF1, K562, ENCSR456ASB | 5.0 M, 6.1 M | 12.6 M | 50 %, 44 % | 99 %, 99 % | 98 to 99 % | 89 to 91 % | 0.95 to 0.98 | no motif | 0.999 |
| RBM22, HepG2, ENCSR456JJQ | 5.8 M, 9.8 M | 28.2 M | 69 %, 62 % | 97 %, 97 % | 98 to 98 % | 86 to 87 % | 0.63 to 0.96 | no motif | 0.956 |
| LARP7, K562, ENCSR456KXI | 7.5 M, 7.4 M | 10.9 M | 32 %, 43 % | 97 %, 98 % | 98 to 98 % | 90 to 92 % | 0.58 to 0.92 | no motif | 0.901 |
| FUS, HepG2, ENCSR464OSH | 13.7 M, 12.1 M | 16.5 M | 3 %, 3 % | 98 %, 98 % | 96 to 97 % | 84 to 88 % | 0.26 to 0.89 | no motif | 0.987 |
| SLBP, K562, ENCSR483NOP | 0.7 M, 1.7 M | 9.1 M | 89 %, 80 % | 97 %, 97 % | 98 to 99 % | 90 to 92 % | 0.84 to 0.98 | no motif | 0.249 |
| SAFB, K562, ENCSR484LAB | 12.8 M, 13.1 M | 16.2 M | 5 %, 6 % | 97 %, 97 % | 99 to 99 % | 91 to 91 % | 0.68 to 0.83 | no motif | 0.997 |
| BCCIP, HepG2, ENCSR485QCG | 5.5 M, 5.8 M | 8.2 M | 23 %, 22 % | 97 %, 97 % | 99 to 99 % | 91 to 92 % | 0.76 to 0.99 | no motif | 0.967 |
| FUBP3, HepG2, ENCSR486YGP | 3.4 M, 2.0 M | 10.4 M | 2 %, 1 % | 98 %, 98 % | 99 to 99 % | 90 to 91 % | 0.59 to 0.78 | no motif | 0.965 |
| UTP18, HepG2, ENCSR488JKQ | 12.1 M, 15.0 M | 18.9 M | 47 %, 39 % | 98 %, 98 % | 99 to 99 % | 89 to 91 % | 0.70 to 0.71 | no motif | 0.947 |
| RBM5, HepG2, ENCSR489ABS | 10.5 M, 10.0 M | 12.8 M | 29 %, 23 % | 98 %, 97 % | 99 to 99 % | 91 to 92 % | 0.44 to 0.85 | no motif | 0.908 |
| UCHL5, HepG2, ENCSR490IEE | 28.4 M, 16.0 M | 9.5 M | 9 %, 11 % | 98 %, 98 % | 99 to 99 % | 90 to 91 % | 0.86 to 0.93 | no motif | 0.978 |
| SRSF7, HepG2, ENCSR513NDD | 3.8 M, 2.3 M | 5.8 M | 41 %, 33 % | 97 %, 96 % | 99 to 99 % | 93 to 94 % | 0.47 to 1.00 | no motif | 0.899 |
| TBRG4, K562, ENCSR506OTC | 5.0 M, 8.6 M | 19.2 M | 78 %, 58 % | 97 %, 97 % | 98 to 98 % | 87 to 89 % | 0.62 to 0.95 | no motif | 0.988 |
| SUGP2, HepG2, ENCSR506UPY | 18.5 M, 16.9 M | 23.4 M | 15 %, 14 % | 99 %, 98 % | 99 to 99 % | 84 to 86 % | 0.45 to 0.83 | no motif | 0.997 |
| HNRNPU, K562, ENCSR520BZQ | 18.7 M, 29.6 M | 11.1 M | 4 %, 4 % | 97 %, 97 % | 99 to 99 % | 93 to 93 % | 0.74 to 0.92 | no motif | 0.996 |
| EFTUD2, HepG2, ENCSR527DXF | 8.7 M, 3.1 M | 22.5 M | 56 %, 82 % | 99 %, 99 % | 97 to 98 % | 86 to 91 % | 0.93 to 1.00 | no motif | 0.960 |
| YBX3, K562, ENCSR529FKI | 14.8 M, 15.1 M | 20.3 M | 33 %, 15 % | 99 %, 99 % | 98 to 98 % | 88 to 91 % | 0.89 to 1.00 | no motif | 0.998 |
| DHX30, K562, ENCSR529GSJ | 6.8 M, 4.3 M | 22.8 M | 60 %, 67 % | 90 %, 91 % | 97 to 98 % | 83 to 88 % | 0.34 to 0.94 | no motif | 0.982 |
| CPSF6, K562, ENCSR532VUB | 5.6 M, 4.0 M | 9.8 M | 46 %, 59 % | 98 %, 97 % | 99 to 99 % | 92 to 93 % | 0.72 to 0.92 | no motif | 0.989 |
| PRPF8, K562, ENCSR534YOI | 7.4 M, 8.6 M | 17.9 M | 24 %, 25 % | 99 %, 99 % | 99 to 99 % | 91 to 92 % | 0.88 to 0.99 | no motif | 0.987 |
| UPF1, HepG2, ENCSR539BEV | 5.8 M, 6.2 M | 7.6 M | 24 %, 19 % | 98 %, 98 % | 96 to 97 % | 89 to 89 % | 0.95 to 0.99 | no motif | 0.977 |
| TROVE2, K562, ENCSR539ZTS | 11.0 M, 12.4 M | 20.1 M | 26 %, 30 % | 98 %, 96 % | 98 to 99 % | 85 to 88 % | 0.82 to 0.98 | no motif | 0.963 |
| AGGF1, HepG2, ENCSR543TPH | 14.2 M, 10.8 M | 19.1 M | 25 %, 33 % | 97 %, 97 % | 98 to 98 % | 85 to 86 % | 0.58 to 0.99 | no motif | 0.840 |
| HNRNPC, HepG2, ENCSR550DVK | 21.2 M, 13.5 M | 11.6 M | 2 %, 22 % | 98 %, 98 % | 99 to 99 % | 85 to 88 % | 0.85 to 0.93 | no motif | 0.968 |
| DHX30, HepG2, ENCSR565DGW | 8.6 M, 6.7 M | 23.5 M | 58 %, 68 % | 93 %, 92 % | 98 to 99 % | 87 to 88 % | 0.40 to 0.94 | no motif | 0.992 |
| TAF15, K562, ENCSR568DZW | 6.8 M, 7.1 M | 10.9 M | 3 %, 4 % | 98 %, 97 % | 97 to 98 % | 86 to 87 % | 0.11 to 0.73 | no motif | 0.998 |
| QKI, HepG2, ENCSR570WLM | 11.3 M, 7.0 M | 18.9 M | 63 %, 73 % | 98 %, 98 % | 98 to 99 % | 83 to 88 % | 0.62 to 0.96 | ACTAA: 23 % (3 %) | 0.944 |
| XRCC6, HepG2, ENCSR571ROL | 9.2 M, 5.8 M | 10.7 M | 15 %, 22 % | 97 %, 96 % | 99 to 99 % | 85 to 88 % | 0.54 to 0.82 | no motif | 0.882 |
| HNRNPUL1, K562, ENCSR571VHI | 5.4 M, 7.4 M | 9.0 M | 14 %, 18 % | 97 %, 97 % | 99 to 99 % | 88 to 91 % | 0.89 to 0.94 | no motif | 0.994 |
| DDX42, K562, ENCSR576SHT | 4.9 M, 4.8 M | 12.4 M | 44 %, 50 % | 97 %, 97 % | 98 to 99 % | 91 to 91 % | 0.43 to 0.96 | no motif | 0.950 |
| SUPV3L1, HepG2, ENCSR580MFX | 5.6 M, 4.1 M | 18.1 M | 60 %, 77 % | 92 %, 92 % | 98 to 99 % | 87 to 90 % | 0.41 to 0.96 | no motif | 0.986 |
| SUPV3L1, K562, ENCSR580OFI | 0.5 M, 0.9 M | 46.2 M | 61 %, 66 % | 95 %, 94 % | 98 to 99 % | 86 to 89 % | 0.44 to 0.98 | no motif | 0.934 |
| ZNF800, K562, ENCSR586DGV | 11.7 M, 19.5 M | 22.5 M | 15 %, 17 % | 98 %, 98 % | 97 to 98 % | 87 to 92 % | 0.59 to 0.83 | no motif | 0.992 |
| HLTF, K562, ENCSR589YHM | 8.5 M, 9.2 M | 4.6 M | 45 %, 39 % | 94 %, 94 % | 98 to 98 % | 85 to 85 % | 0.44 to 0.93 | no motif | 0.998 |
| AQR, K562, ENCSR606BPV | 7.2 M, 4.6 M | 18.4 M | 63 %, 61 % | 99 %, 99 % | 98 to 98 % | 88 to 91 % | 0.98 to 0.99 | no motif | 0.998 |
| TIA1, HepG2, ENCSR623VEQ | 5.1 M, 6.7 M | 7.4 M | 8 %, 11 % | 98 %, 98 % | 99 to 99 % | 92 to 93 % | 0.92 to 0.98 | no motif | 0.910 |
| KHDRBS1, K562, ENCSR628IDK | 13.1 M, 15.3 M | 14.5 M | 3 %, 3 % | 96 %, 97 % | 99 to 99 % | 91 to 92 % | 0.79 to 0.91 | no motif | 0.984 |
| DGCR8, adrenal gland, ENCSR634MFO | 0.8 M, 0.9 M | 6.8 M | 95 %, 94 % | 97 %, 97 % | 95 to 97 % | 78 to 84 % | 0.18 to 0.65 | no motif | 0.525 |
| GPKOW, K562, ENCSR647CLF | 4.6 M, 4.9 M | 20.3 M | 66 %, 60 % | 98 %, 97 % | 98 to 98 % | 90 to 91 % | 0.82 to 0.92 | no motif | 0.971 |
| HLTF, HepG2, ENCSR647HOX | 14.0 M, 14.6 M | 26.2 M | 31 %, 40 % | 97 %, 97 % | 98 to 99 % | 87 to 89 % | 0.54 to 0.87 | no motif | 0.998 |
| DDX3X, HepG2, ENCSR648LAH | 10.6 M, 4.8 M | 24.1 M | 51 %, 73 % | 98 %, 97 % | 97 to 98 % | 85 to 89 % | 0.48 to 0.82 | no motif | 0.953 |
| DROSHA, K562, ENCSR653HQC | 4.6 M, 11.6 M | 27.3 M | 81 %, 53 % | 98 %, 98 % | 98 to 98 % | 90 to 92 % | 0.53 to 0.97 | no motif | 0.983 |
| XRN2, HepG2, ENCSR655NZA | 14.7 M, 9.0 M | 21.4 M | 23 %, 37 % | 97 %, 95 % | 97 to 99 % | 83 to 88 % | 0.47 to 0.98 | no motif | 0.645 |
| XRN2, K562, ENCSR657TZB | 7.3 M, 5.3 M | 10.0 M | 23 %, 16 % | 97 %, 97 % | 99 to 99 % | 91 to 91 % | 0.36 to 0.96 | no motif | 0.893 |
| ZNF622, K562, ENCSR657TZZ | 10.9 M, 9.8 M | 29.2 M | 61 %, 32 % | 99 %, 99 % | 99 to 99 % | 91 to 92 % | 0.89 to 0.92 | no motif | 0.999 |
| SMNDC1, K562, ENCSR658IQB | 12.6 M, 11.1 M | 15.9 M | 20 %, 18 % | 98 %, 96 % | 98 to 99 % | 87 to 88 % | 0.96 to 0.99 | no motif | 0.854 |
| ZRANB2, K562, ENCSR663NRA | 2.3 M, 10.0 M | 17.2 M | 88 %, 53 % | 98 %, 97 % | 98 to 99 % | 84 to 88 % | 0.63 to 0.97 | no motif | 0.789 |
| BUD13, K562, ENCSR663WES | 19.0 M, 17.2 M | 21.0 M | 18 %, 26 % | 98 %, 99 % | 98 to 99 % | 93 to 93 % | 0.86 to 0.95 | no motif | 0.998 |
| GRSF1, HepG2, ENCSR668MJX | 7.2 M, 9.6 M | 14.1 M | 63 %, 36 % | 57 %, 58 % | 98 to 99 % | 89 to 91 % | 0.87 to 0.99 | no motif | 0.987 |
| ZNF800, HepG2, ENCSR685AUR | 13.1 M, 6.9 M | 14.7 M | 26 %, 35 % | 98 %, 98 % | 98 to 98 % | 92 to 93 % | 0.73 to 0.87 | no motif | 0.978 |
| EXOSC5, HepG2, ENCSR693JWP | 17.0 M, 21.6 M | 16.7 M | 13 %, 19 % | 98 %, 98 % | 98 to 98 % | 85 to 87 % | 0.52 to 0.91 | no motif | 0.971 |
| ZC3H11A, K562, ENCSR712IAG | 2.6 M, 6.3 M | 21.4 M | 81 %, 67 % | 97 %, 97 % | 98 to 98 % | 88 to 90 % | 0.46 to 0.85 | no motif | 0.965 |
| G3BP1, HepG2, ENCSR721HPX | 11.2 M, 16.2 M | 18.7 M | 27 %, 25 % | 99 %, 99 % | 98 to 98 % | 88 to 90 % | 0.78 to 0.94 | no motif | 0.989 |
| AGGF1, K562, ENCSR725ARB | 8.1 M, 14.9 M | 20.3 M | 53 %, 27 % | 96 %, 97 % | 97 to 98 % | 85 to 87 % | 0.42 to 0.96 | no motif | 0.993 |
| UTP3, K562, ENCSR734ZHL | 3.8 M, 2.2 M | 26.7 M | 84 %, 82 % | 94 %, 94 % | 97 to 98 % | 81 to 83 % | 0.50 to 0.82 | no motif | 0.169 |
| YBX3, HepG2, ENCSR735HOK | 24.2 M, 27.4 M | 25.9 M | 14 %, 13 % | 99 %, 99 % | 98 to 98 % | 91 to 93 % | 0.95 to 0.99 | no motif | 0.996 |
| GTF2F1, K562, ENCSR736AAG | 8.0 M, 5.5 M | 13.3 M | 29 %, 50 % | 98 %, 96 % | 98 to 99 % | 88 to 90 % | 0.74 to 0.89 | no motif | 0.923 |
| APOBEC3C, K562, ENCSR739VVT | 6.1 M, 8.5 M | 14.3 M | 77 %, 22 % | 97 %, 98 % | 98 to 98 % | 90 to 92 % | 0.77 to 0.98 | no motif | 0.960 |
| IGF2BP1, HepG2, ENCSR744GEU | 4.6 M, 6.5 M | 8.8 M | 8 %, 11 % | 98 %, 98 % | 98 to 98 % | 94 to 94 % | 0.94 to 1.00 | no motif | 0.986 |
| RBM15, HepG2, ENCSR754NDA | 10.1 M, 2.7 M | 12.8 M | 70 %, 87 % | 97 %, 97 % | 98 to 98 % | 88 to 89 % | 0.74 to 0.86 | no motif | 0.960 |
| HNRNPUL1, HepG2, ENCSR755TJC | 6.6 M, 9.1 M | 17.3 M | 53 %, 11 % | 98 %, 98 % | 99 to 99 % | 92 to 93 % | 0.65 to 0.95 | no motif | 0.973 |
| RPS3, HepG2, ENCSR766FAC | 16.9 M, 14.1 M | 21.1 M | 21 %, 15 % | 98 %, 98 % | 97 to 98 % | 87 to 88 % | 0.57 to 0.95 | no motif | 0.966 |
| HNRNPA1, HepG2, ENCSR769UEW | 17.6 M, 9.1 M | 7.8 M | 13 %, 10 % | 98 %, 98 % | 99 to 99 % | 91 to 93 % | 0.70 to 0.93 | no motif | 0.976 |
| SRSF9, HepG2, ENCSR773KRC | 6.4 M, 4.4 M | 8.8 M | 25 %, 30 % | 97 %, 97 % | 99 to 99 % | 92 to 94 % | 0.75 to 0.89 | no motif | 0.943 |
| FXR1, K562, ENCSR774RFN | 7.9 M, 8.9 M | 2.6 M | 23 %, 32 % | 98 %, 98 % | 98 to 98 % | 88 to 89 % | 0.78 to 0.90 | no motif | 0.864 |
| ILF3, HepG2, ENCSR786TSC | 17.0 M, 11.0 M | 11.1 M | 20 %, 33 % | 96 %, 96 % | 97 to 97 % | 74 to 81 % | 0.56 to 0.76 | no motif | 0.934 |
| HNRNPL, K562, ENCSR795CAI | 12.3 M, 14.8 M | 18.4 M | 35 %, 13 % | 97 %, 97 % | 98 to 98 % | 85 to 88 % | 0.72 to 0.85 | ACACA: 13 % (1 %) | 1.000 |
| LARP4, HepG2, ENCSR805SRN | 11.0 M, 10.7 M | 17.2 M | 39 %, 37 % | 98 %, 98 % | 99 to 99 % | 87 to 90 % | 0.91 to 0.99 | no motif | 0.998 |
| CDC40, HepG2, ENCSR815VVI | 11.4 M, 5.2 M | 15.0 M | 70 %, 45 % | 98 %, 98 % | 99 to 99 % | 88 to 89 % | 0.41 to 0.98 | no motif | 0.990 |
| AATF, K562, ENCSR819XBT | 18.5 M, 14.1 M | 23.9 M | 23 %, 36 % | 98 %, 97 % | 97 to 98 % | 85 to 87 % | 0.42 to 0.94 | no motif | 0.977 |
| NOL12, HepG2, ENCSR820DQJ | 16.7 M, 17.5 M | 17.8 M | 24 %, 19 % | 98 %, 98 % | 97 to 98 % | 85 to 89 % | 0.62 to 0.82 | no motif | 0.894 |
| PABPN1, HepG2, ENCSR820UYE | 10.1 M, 10.6 M | 15.2 M | 12 %, 9 % | 98 %, 98 % | 97 to 97 % | 84 to 88 % | 0.60 to 0.88 | no motif | 0.983 |
| POLR2G, HepG2, ENCSR820WHR | 8.5 M, 7.5 M | 14.9 M | 49 %, 52 % | 99 %, 98 % | 98 to 99 % | 86 to 89 % | 0.69 to 0.90 | no motif | 0.935 |
| AARS, K562, ENCSR825SVO | 2.2 M, 3.0 M | 25.4 M | 86 %, 88 % | 97 %, 96 % | 98 to 98 % | 86 to 88 % | 0.28 to 0.89 | no motif | 0.767 |
| HNRNPK, HepG2, ENCSR828ZID | 5.5 M, 5.3 M | 7.4 M | 5 %, 7 % | 97 %, 97 % | 99 to 99 % | 92 to 94 % | 0.67 to 0.89 | CCC: 84 % (23 %) | 0.996 |
| BUD13, HepG2, ENCSR830BSQ | 17.2 M, 17.8 M | 31.8 M | 36 %, 32 % | 99 %, 99 % | 98 to 98 % | 89 to 91 % | 0.85 to 0.95 | no motif | 0.964 |
| DROSHA, HepG2, ENCSR834YLD | 12.8 M, 16.6 M | 12.4 M | 59 %, 28 % | 98 %, 98 % | 99 to 99 % | 92 to 93 % | 0.57 to 0.96 | no motif | 0.955 |
| CSTF2T, K562, ENCSR840DRD | 7.4 M, 11.9 M | 13.4 M | 12 %, 10 % | 97 %, 96 % | 99 to 99 % | 92 to 93 % | 0.86 to 0.94 | no motif | 0.999 |
| TAF15, HepG2, ENCSR841EQA | 12.8 M, 12.1 M | 14.6 M | 2 %, 2 % | 98 %, 98 % | 99 to 99 % | 90 to 91 % | 0.36 to 0.67 | no motif | 0.985 |
| EFTUD2, K562, ENCSR844RVX | 4.2 M, 4.3 M | 22.8 M | 62 %, 72 % | 99 %, 99 % | 99 to 99 % | 93 to 94 % | 0.85 to 1.00 | no motif | 0.992 |
| DDX55, HepG2, ENCSR845VGB | 6.6 M, 3.9 M | 17.6 M | 50 %, 77 % | 99 %, 98 % | 99 to 99 % | 89 to 92 % | 0.71 to 0.88 | no motif | 0.938 |
| LIN28B, HepG2, ENCSR861GYE | 7.0 M, 5.0 M | 8.4 M | 4 %, 5 % | 99 %, 98 % | 98 to 99 % | 85 to 86 % | 0.80 to 0.94 | no motif | 0.947 |
| NONO, K562, ENCSR861PAR | 12.4 M, 10.5 M | 16.1 M | 5 %, 11 % | 98 %, 97 % | 98 to 99 % | 86 to 88 % | 0.76 to 0.90 | no motif | 0.992 |
| NPM1, K562, ENCSR867DSZ | 1.9 M, 5.3 M | 12.9 M | 58 %, 27 % | 94 %, 96 % | 99 to 99 % | 89 to 90 % | 0.11 to 0.98 | no motif | 0.863 |
| YWHAG, K562, ENCSR867ZVK | 9.1 M, 7.0 M | 12.2 M | 13 %, 10 % | 95 %, 96 % | 98 to 99 % | 83 to 85 % | 0.54 to 0.88 | no motif | 0.938 |
| BCLAF1, HepG2, ENCSR876EYA | 8.4 M, 13.5 M | 32.6 M | 9 %, 17 % | 99 %, 99 % | 99 to 99 % | 90 to 92 % | 0.90 to 0.92 | no motif | 0.999 |
| FASTKD2, K562, ENCSR887FHF | 4.3 M, 6.3 M | 25.0 M | 47 %, 43 % | 85 %, 89 % | 98 to 99 % | 90 to 91 % | 0.59 to 0.85 | no motif | 0.926 |
| EWSR1, K562, ENCSR887LPK | 5.2 M, 4.5 M | 14.2 M | 2 %, 2 % | 96 %, 97 % | 99 to 99 % | 92 to 93 % | 0.68 to 0.88 | no motif | 0.971 |
| LARP4, K562, ENCSR888YTT | 5.9 M, 3.1 M | 11.5 M | 35 %, 75 % | 97 %, 96 % | 98 to 98 % | 89 to 90 % | 0.55 to 0.76 | no motif | 0.733 |
| NIPBL, K562, ENCSR891RIC | 12.2 M, 7.2 M | 22.0 M | 51 %, 63 % | 96 %, 97 % | 98 to 98 % | 86 to 88 % | 0.63 to 0.98 | no motif | 0.945 |
| DDX6, K562, ENCSR893EFU | 4.5 M, 9.3 M | 19.0 M | 76 %, 57 % | 98 %, 98 % | 98 to 99 % | 92 to 93 % | 0.45 to 0.90 | no motif | 0.972 |
| U2AF2, K562, ENCSR893RAV | 7.9 M, 9.7 M | 7.9 M | 17 %, 13 % | 98 %, 98 % | 99 to 99 % | 93 to 93 % | 0.92 to 0.97 | no motif | 0.955 |
| DDX55, K562, ENCSR923NKN | 7.1 M, 7.8 M | 16.9 M | 50 %, 39 % | 99 %, 98 % | 98 to 98 % | 84 to 90 % | 0.42 to 0.89 | no motif | 0.983 |
| DGCR8, K562, ENCSR947JVR | 4.3 M, 4.5 M | 7.9 M | 18 %, 27 % | 98 %, 97 % | 98 to 98 % | 87 to 88 % | 0.79 to 0.96 | no motif | 0.979 |
| GRWD1, HepG2, ENCSR893NWB | 19.5 M, 18.0 M | 19.7 M | 5 %, 5 % | 99 %, 99 % | 99 to 99 % | 90 to 92 % | 0.93 to 0.96 | no motif | 0.983 |
| FTO, HepG2, ENCSR903PRV | 22.7 M, 13.3 M | 11.0 M | 21 %, 9 % | 98 %, 98 % | 98 to 98 % | 91 to 93 % | 0.68 to 0.85 | no motif | 0.982 |
| SDAD1, K562, ENCSR906ZJF | 8.1 M, 14.6 M | 18.8 M | 45 %, 14 % | 93 %, 97 % | 96 to 97 % | 82 to 87 % | 0.22 to 0.61 | no motif | 0.744 |
| ZC3H11A, HepG2, ENCSR907GUB | 11.0 M, 12.3 M | 17.7 M | 45 %, 34 % | 98 %, 98 % | 98 to 99 % | 87 to 89 % | 0.39 to 0.80 | no motif | 0.997 |
| TBRG4, HepG2, ENCSR916SRV | 1.4 M, 1.9 M | 19.9 M | 90 %, 89 % | 98 %, 98 % | 98 to 99 % | 87 to 88 % | 0.70 to 0.93 | no motif | 0.403 |
| EIF3H, HepG2, ENCSR916XIV | 6.7 M, 5.8 M | 20.7 M | 66 %, 71 % | 98 %, 98 % | 98 to 99 % | 91 to 92 % | 0.33 to 0.96 | no motif | 0.842 |
| CSTF2T, HepG2, ENCSR919HSE | 13.7 M, 12.5 M | 16.8 M | 15 %, 6 % | 95 %, 95 % | 98 to 99 % | 89 to 90 % | 0.87 to 0.94 | no motif | 0.960 |
| XPO5, HepG2, ENCSR921SXC | 8.9 M, 8.6 M | 25.6 M | 59 %, 55 % | 98 %, 97 % | 98 to 99 % | 87 to 88 % | 0.89 to 0.98 | no motif | 0.998 |
| PCBP1, K562, ENCSR922WJV | 11.9 M, 12.3 M | 21.4 M | 17 %, 13 % | 98 %, 98 % | 97 to 97 % | 87 to 89 % | 0.59 to 0.94 | no motif | 0.982 |
| DDX3X, K562, ENCSR930BZL | 7.6 M, 7.0 M | 16.4 M | 35 %, 26 % | 97 %, 97 % | 99 to 99 % | 88 to 91 % | 0.75 to 0.86 | no motif | 0.912 |
| SAFB2, K562, ENCSR943MHU | 14.9 M, 13.5 M | 16.1 M | 7 %, 8 % | 95 %, 95 % | 99 to 99 % | 90 to 91 % | 0.68 to 0.85 | no motif | 0.993 |
| PABPC4, K562, ENCSR958FKZ | 6.4 M, 1.6 M | 19.7 M | 20 %, 73 % | 98 %, 97 % | 98 to 98 % | 86 to 88 % | 0.78 to 0.96 | no motif | 0.961 |
| LARP7, HepG2, ENCSR961OKA | 3.5 M, 1.7 M | 8.9 M | 54 %, 73 % | 98 %, 97 % | 97 to 98 % | 87 to 91 % | 0.83 to 0.92 | no motif | 0.799 |
| UTP18, K562, ENCSR964VOX | 8.8 M, 9.0 M | 19.5 M | 64 %, 62 % | 98 %, 98 % | 98 to 98 % | 88 to 90 % | 0.55 to 0.88 | no motif | 0.951 |
| SFPQ, HepG2, ENCSR965DLL | 9.3 M, 4.9 M | 15.7 M | 32 %, 30 % | 98 %, 98 % | 99 to 99 % | 92 to 93 % | 0.35 to 0.83 | no motif | 0.992 |
| DDX52, HepG2, ENCSR970FEW | 11.6 M, 12.8 M | 17.7 M | 44 %, 37 % | 98 %, 98 % | 98 to 99 % | 86 to 87 % | 0.47 to 0.95 | no motif | 0.989 |
| LIN28B, K562, ENCSR970NKP | 7.2 M, 5.2 M | 6.6 M | 14 %, 10 % | 98 %, 98 % | 97 to 98 % | 87 to 88 % | 0.68 to 0.98 | no motif | 0.986 |
| FXR2, HepG2, ENCSR973HOJ | 12.2 M, 10.6 M | 21.5 M | 22 %, 34 % | 99 %, 98 % | 98 to 98 % | 89 to 90 % | 0.65 to 0.83 | no motif | 0.929 |
| IGF2BP1, K562, ENCSR975KIR | 5.3 M, 3.6 M | 6.0 M | 16 %, 27 % | 99 %, 98 % | 99 to 99 % | 95 to 95 % | 0.97 to 1.00 | no motif | 0.884 |
| PRPF4, HepG2, ENCSR977OXG | 10.8 M, 9.0 M | 11.8 M | 14 %, 14 % | 98 %, 98 % | 97 to 98 % | 88 to 92 % | 0.83 to 0.92 | no motif | 0.988 |
| STAU2, HepG2, ENCSR979EWD | 13.3 M, 9.6 M | 14.8 M | 8 %, 15 % | 98 %, 98 % | 59 to 61 % | 87 to 88 % | 0.36 to 0.92 | no motif | 0.968 |
| FAM120A, HepG2, ENCSR987NYS | 7.1 M, 8.2 M | 15.8 M | 17 %, 20 % | 97 %, 97 % | 98 to 99 % | 92 to 93 % | 0.85 to 0.99 | no motif | 0.772 |
| FTO, K562, ENCSR989SMC | 8.6 M, 7.0 M | 19.5 M | 49 %, 52 % | 98 %, 98 % | 99 to 99 % | 91 to 92 % | 0.59 to 0.78 | no motif | 0.984 |
| SRSF1, HepG2, ENCSR989VIY | 8.6 M, 6.3 M | 8.1 M | 14 %, 18 % | 98 %, 98 % | 97 to 98 % | 91 to 92 % | 0.42 to 0.85 | no motif | 0.944 |
| TROVE2, HepG2, ENCSR993FMY | 12.5 M, 12.5 M | 18.0 M | 20 %, 14 % | 97 %, 96 % | 99 to 99 % | 90 to 92 % | 0.55 to 0.90 | no motif | 0.873 |
| IGF2BP3, HepG2, ENCSR993OLA | 8.8 M, 7.3 M | 6.6 M | 15 %, 21 % | 98 %, 98 % | 99 to 99 % | 93 to 94 % | 0.85 to 0.96 | no motif | 0.987 |
| DDX24, K562, ENCSR999WKT | 12.0 M, 9.7 M | 16.3 M | 29 %, 21 % | 98 %, 98 % | 98 to 98 % | 93 to 93 % | 0.50 to 0.79 | no motif | 0.996 |
| GRWD1, K562, ENCSR999YGP | 7.5 M, 11.6 M | 16.5 M | 21 %, 28 % | 99 %, 99 % | 98 to 98 % | 91 to 91 % | 0.92 to 0.95 | no motif | 0.999 |

- **The six of batch 1 that ran again have more of ENCODE's places than before:** RBFOX2 99 % (97 to 98 before), QKI 99 % (97), PUM2 98 to 99 % (97 to 98), PTBP1 98 to 99 % (96), HNRNPL 97 to 98 % (96 to 97), HNRNPU 98 % (97 to 98). Of our places ENCODE has 1 to 3 points fewer, except for QKI. Use these runs, not those of [batch 1](#eclip-krongenome).
- **DDX43, ENCSR008MQM, has only 86 to 95 % of ENCODE's places, and most of the others are mistakes of ENCODE.** Between the RNA and the adapter these single reads carry a barcode of the sample, `GATATCGA`. We cut it off, ENCODE did not. Of its 33,703 reads at places we lack (replicate 1, plus strand, chromosome 1) 80 % still end with the barcode, and 68 % have fewer than 18 bases without it, too few to be placed; of the reads at places we share it is 39 and 0.2 %. So many of its RNA pieces were very short: we drop 20 % of the reads of replicate 1 as too short.
- **The same in the four others with single reads and 92 to 96 %:** at the places we lack, 65 % of ENCODE's reads end with the barcode in EXOSC10, ENCSR521GON, replicate 1, at the shared places 35 %; 68 % of ENCODE's reads end with the barcode in ELAVL1, ENCSR090LNQ, replicate 2, 73 % in FXR1, ENCSR248TXP, and 63 % in GARS, ENCSR448GXJ, both replicate 1; at the shared places 42, 58 and 34 %. The remaining reads were not traced, nor those of TARDBP, ENCSR720BJU (94 to 96 %), whose reads are paired and have no such barcode.
- **NSUN2 in K562, ENCSR081JYH: use it, although `check_run.py` says "do not use".** Only 80 and 77 % of its ends in genes lie on the strand of the gene. The protein changes transfer RNA, and its crosslinks pile up on a few genes of transfer RNA: on chromosome 6 the 300 strongest windows of 100 bases hold 94 and 97 % of the ends, and the strongest, at 28,812,000, lies opposite an annotated gene. Without these windows 96 and 94 % are on the right strand, on chromosome 17 94 to 97 % with or without them. ENCODE has the same places (98 %) with the same counts (correlation 1.00).
- **SF3B1 in K562, ENCSR133QEA: use with care, better not alone.** 94 and 95 % of its reads are copies, so only 1.1 and 0.9 million crosslinks are left, and only 19 % of the strong places of one replicate are in the other.
- **SLBP in K562, ENCSR483NOP: use it, although `check_run.py` says "with care".** It counts places with 10 reads per million as strong, and replicate 1 has only 0.21 million crosslinks with one place, replicate 2 0.58 million, since 89 and 80 % of the reads are copies: a strong place is then 2 reads in replicate 1. The protein binds the messenger RNA of the histones, and there the replicates agree: 16.7 and 17.6 % of the crosslinks with one place lie in 121 histone genes, 0.2 % of the input's, and the rank correlation between the replicates over these genes is 0.98. Too few reads for places outside the histone genes.
- **SERBP1, ENCSR121GQH, and ZC3H8, ENCSR181NRW: use them too.** They had the same false warning: with few crosslinks, 10 per million is only 2 to 13 reads. Since `1f6e082` a strong place needs at least 10 crosslinks, and `replicates_agree` is then 0.97 for SERBP1, 0.88 for ZC3H8 and 0.91 for SLBP (the lead's count over the finished runs; the table keeps the values of the older check). SF3B1 keeps its warning (0.36), and FXR2, RPS10 and DKC1 stay just under 0.8, so few reads are not their reason.
- **Use with care, since the replicates share fewer strong places:** RPS10, ENCSR937RSF, and FXR2, ENCSR224QWC (78 % both), DKC1 in HepG2, ENCSR301TFY (79 %). The limit is 80 %; the reasons were not looked for.
- **GRSF1 in HepG2, ENCSR668MJX: use it, although `check_run.py` says "do not use".** Only 57 and 58 % of its ends in genes lie on the strand of the gene. The protein works in the mitochondria: 57 and 59 % of its crosslinks with one place are on the mitochondrial genome, nine in ten of them on the minus strand, where few genes lie. On chromosome 21 98 and 97 % are on the strand of the gene. FASTKD2, ENCSR887FHF (85 and 89 %), is such a case too, with 38 and 21 % of the crosslinks on the mitochondrial genome.
- **UTP3 in K562, ENCSR734ZHL: use with care, better not alone.** Only 17 % of the strong places of one replicate are in the other, by the check that asks for at least 10 crosslinks; 84 and 82 % of its reads are copies.
- **Use with care, since the replicates share fewer strong places, also by the new check:** DGCR8 in the adrenal gland, ENCSR634MFO (52 %, with 95 and 94 % copies, and only 78 to 84 % of our places are ENCODE's), XRN2 in HepG2, ENCSR655NZA (64 %), LARP4 in K562, ENCSR888YTT (73 %), AARS, ENCSR825SVO (77 %, with 86 and 88 % copies), and ZRANB2, ENCSR663NRA (79 %, with 88 % copies in replicate 1).
- **STAU2 in HepG2, ENCSR979EWD, has only 59 to 61 % of ENCODE's places, because ENCODE has published only a part of its reads; use it, with that smaller depth.** ENCODE's BAM files name each read. Of its reads on chromosome 1 at places we lack, only 2 and 3 % are in the FASTQ files of the two replicates, at the places we share 87 and 91 % (one read in ten looked at). The reads that are not there come from the same lane. ENCODE often gives one library two barcodes; that only one of two parts was published is likely, not proven. ENCODE does not say where the random bases are either: we found them, ten at the start of the second read, and ENCODE's read names carry ten too.
- **TBRG4 in HepG2, ENCSR916SRV: use it for the mitochondrial genome only.** 90 and 89 % of its reads are copies. About 245 of the strong windows of each replicate (100 bases, at least 10 crosslinks) lie on the mitochondrial genome, where the protein works: 98 and 100 % of them come back in the other replicate, and only 27 and 22 % are as strong in the input. Of the windows in protein coding genes only 31 and 64 % come back. That is why only 40 % of all agree.
- **FAM120A in HepG2, ENCSR987NYS: use the places that both replicates have.** 97 % of the strong windows of replicate 2 are in replicate 1, but only 77 % of those of replicate 1 in replicate 2. Few are as strong in the input (19 and 15 %).
- **SDAD1 in K562, ENCSR906ZJF (74 %), and LARP7 in HepG2, ENCSR961OKA (80 %): use with care.** They have few crosslinks with one place, 0.51 and 0.85 million, and 0.78 and 0.26 million. In both, the windows in the genes of small nucleolar RNA agree best (82 to 98 %), those in protein coding genes less (75 to 94 %).
- **The same look at the earlier ones with care** (`strong windows` as above; the share that comes back in the other replicate): in DGCR8 the windows in genes of micro-RNA, its known target, come back (98 and 83 %) and are not in the input (2 and 1 %), those in protein coding genes do not (34 and 41 %): use it for micro-RNA. In XRN2, replicate 1, 77 % of the strong windows are as strong in the input, so it shows mostly background: take replicate 2 with care. In UTP3 only 27 and 9 % of the windows in protein coding genes come back. For LARP4, AARS and ZRANB2 no single reason was found.
- **APOBEC3C, ENCSR739VVT, and EXOSC5, ENCSR693JWP, have 98 % of ENCODE's places.** ENCODE does not say where their random barcode is; we found it in the reads, and this agreement speaks for it.
- **NSUN2 in HepG2, ENCSR379GZS: use with care.** 26 % of the reads of replicate 1 have the same bases where random ones are expected, and only 9.9 of 18.4 million reads are left after trimming.
- The correlation with ENCODE is low on single strands, 0.06 at the lowest (RNF187 and RYBP, minus strand of replicate 1), though 98 % of the places are there. In earlier runs this came from small RNA genes; here it was not looked at.

## 2026-12-30 — simulated test of `dna` with the warning of many false translocations: passed

Commit `3a2d31a`, job 7063908, 16 cores, 29 min 27 s, 11 GB of memory at most: the stage `first` 7 min 32 s, `inputs` 21 min 2 s.

- The quality report is made in both stages and shows the new column, "Translocations with at most 5 reads". It is 0 for all eight samples, and none has a false warning.
- **Not tested here: the warning itself.** The simulated reads give no weak translocations, so only the unit test has seen it. The same count, made by hand on real genomes, gives 25,594 for PGA16, which would be warned of, and 77 and 2 for PGA21 and PGA2, which would not ([entry of Genom Austria](#austria)).

## 2026-12-30 — `dna` on the other 22 genomes of Genom Austria (R27): all 22 can be used, but in PGA5, PGA7, PGA15, PGA16 and PGA22 not the translocations with few reads; no truth set

<a id="austria"></a>
Job array 7062767, commit `e7e896a`, 16 cores each, at most three at once, the smallest file first. The input is a BAM file whose reference is not proven, so the reads are aligned again on `human`. PGA6 was the first of all, see [the entry of 26 December](#pga6).

| | Mean depth; bases with 20 or more | Copies among the reads | Insert size, median | Aligned | Copies of X and Y | Structural variants | Chromosome 20: single bases, insertions and deletions | Transitions per transversion; two different alleles per two equal ones | Reads without the variant where both copies have it | Time, disk |
|---|---|---|---|---|---|---|---|---|---|---|
| PGA21 | 26.4; 82 % | 9.4 % | 418 | 99.7 % | 0.99 and 0.98, XY | 15,893 | 84,009 and 17,627 | 2.08; 1.62 | 0.38 % | 7 h 41 min, 52 GB |
| PGA2 | 30.4; 90 % | 2.2 % | 403 | 93.6 % | 2.02 and 0.00, XX | 11,208 | 83,846 and 17,365 | 2.09; 1.75 | 0.14 % | 7 h 6 min, 44 GB |
| PGA4 | 42.0; 94 % | 3.2 % | 431 | 98.3 % | 1.03 and 1.04, XY | 15,927 | 82,939 and 17,051 | 2.07; 1.66 | 0.13 % | 6 h 37 min, 47 GB |
| PGA12 | 29.4; 89 % | 17.6 % | 397 | 99.3 % | 1.97 and 0.00, XX | 16,971 | 86,690 and 18,158 | 2.08; 1.75 | 0.45 % | 7 h 42 min, 54 GB |
| PGA15 | 30.4; 87 % | 15.4 % | 417 | 99.2 % | 0.98 and 0.96, XY | 17,604, of them 796 translocations | 86,357 and 18,573 | 2.08; 1.60 | 0.61 % | 7 h 8 min, 52 GB |
| PGA16 | 27.9; 79 % | 18.4 % | 413 | 98.9 % | 1.83 and 0.01, XX | **43,303**, of them 26,771 translocations | 82,540 and 17,733 | 2.08; 1.63 | 0.66 % | 8 h 45 min, 50 GB |
| PGA13 | 32.9; 92 % | 17.5 % | 401 | 99.4 % | 2.01 and 0.01, XX | 17,328 | 85,912 and 18,106 | 2.10; 1.51 | 0.54 % | 7 h 33 min, 59 GB |
| PGA23 | 31.6; 89 % | 17.8 % | 417 | 99.0 % | 1.00 and 0.98, XY | 17,487 | 84,593 and 18,469 | 2.09; 1.82 | 0.55 % | 7 h 28 min, 56 GB |
| PGA22 | 31.3; 92 % | 17.6 % | 416 | 98.8 % | 1.96 and 0.00, XX | 18,218, of them 808 translocations | 83,995 and 18,249 | 2.10; 1.55 | 0.61 % | 6 h 57 min, 56 GB |
| PGA17 | 33.2; 93 % | 15.4 % | 408 | 98.8 % | 2.00 and 0.00, XX | 17,613 | 83,276 and 18,351 | 2.11; 1.64 | 0.58 % | 7 h 1 min, 55 GB |
| PGA10 | 19.9; 55 % | 24.6 % | 463 | 99.3 % | 1.02 and 0.71, XY | 12,333 | 82,065 and 15,480 | 2.07; 1.62 | 0.62 % | 9 h 22 min, 59 GB |
| PGA9 | 22.7; 72 % | 26.3 % | 442 | 99.6 % | 2.02 and 0.00, XX | 14,191 | 86,002 and 16,884 | 2.08; 1.85 | 0.58 % | 8 h 27 min, 58 GB |
| PGA5 | 23.0; 71 % | 26.0 % | 452 | 99.5 % | 0.99 and 0.96, XY | 15,466, of them 1,074 translocations | 85,469 and 17,272 | 2.12; 1.69 | 0.63 % | 7 h 32 min, 59 GB |
| PGA14 | 37.0; 92 % | 15.0 % | 416 | 99.2 % | 1.00 and 1.00, XY | 17,810 | 83,231 and 18,032 | 2.08; 1.60 | 0.52 % | 7 h 6 min, 62 GB |
| PGA8 | 23.8; 75 % | 25.3 % | 445 | 99.6 % | 1.02 and 1.04, XY | 14,688 | 85,103 and 17,002 | 2.05; 1.69 | 0.60 % | 7 h 46 min, 60 GB |
| PGA18 | 27.8; 84 % | 16.4 % | 424 | 94.6 % | 1.04 and 1.05, XY | 16,083 | 83,590 and 17,670 | 2.04; 1.43 | 0.77 % | 7 h 35 min, 64 GB |
| PGA7 | 25.1; 78 % | 25.8 % | 441 | 99.6 % | 0.99 and 0.92, XY | 16,782, of them 1,432 translocations | 82,361 and 16,950 | 2.09; 1.74 | 0.61 % | 7 h 45 min, 62 GB |
| PGA11 | 25.0; 81 % | 26.7 % | 456 | 99.6 % | 2.02 and 0.01, XX | 15,109 | 86,154 and 17,216 | 2.07; 1.70 | 0.64 % | 8 h 0 min, 64 GB |
| PGA19 | 30.3; 91 % | 15.7 % | 421 | 94.9 % | 2.02 and 0.01, XX | 16,557 | 83,668 and 18,156 | 2.08; 1.67 | 0.58 % | 7 h 15 min, 66 GB |
| PGA20 | 29.6; 90 % | 15.7 % | 423 | 94.6 % | 2.02 and 0.01, XX | 16,428 | 86,783 and 18,331 | 2.07; 1.70 | 0.69 % | 7 h 38 min, 67 GB |
| PGA3 | 38.1; 93 % | 19.9 % | 399 | 99.5 % | 1.03 and 1.03, XY | 18,084 | 83,164 and 17,969 | 2.07; 1.69 | 0.40 % | 8 h 0 min, 70 GB |
| PGA1 | 41.6; 94 % | 3.0 % | 380 | 98.6 % | 1.01 and 1.04, XY | 11,883 | 82,926 and 17,768 | 2.08; 1.91 | 0.14 % | 7 h 27 min, 58 GB |

- **PGA1 is usable, with a good depth of 41.6; only PGA4 has more (42.0).** The report finds nothing unusual. Only 3 translocations pass, each with 12 reads or more. No foreign reads are seen: reads with the reference base are 0.056 % against 0.005 % errors, but 99.4 % of the places have none at all, and no other genome explains the few there are. Like PGA2 it has reads of 100 bases and fewer structural variants than most (11,883), and here too only those under 300 bases are fewer: 8,313 insertions and deletions, with 3,382 longer ones.
- **PGA19 is usable.** The report finds nothing unusual, and only 1 of the 35 translocations that pass rests on 5 reads or fewer. 5.1 % of the reads fit nowhere, mostly phiX as in PGA18: 79 % of 50,000 such reads have a stretch of 31 bases of it. Its foreign reads are 0.148 % reads with the reference base against 0.004 % errors.
- **PGA20 is usable.** The report finds nothing unusual, and only 2 of the 46 translocations that pass rest on 5 reads or fewer. 5.4 % of the reads fit nowhere, mostly phiX as in PGA18 and PGA19: 79 % of 50,000 such reads have a stretch of 31 bases of it.
- **PGA3 is usable, with a good depth of 38.** The report finds nothing unusual, and only 1 of the 36 translocations that pass rests on 5 reads or fewer. It is in one library with PGA12 and PGA13 (PGPC_12_13_14), and the largest foreign shares of each of the three are from the other two: PGA3 has 0.15 and 0.10 % of their reads, they have 0.19 and 0.31 % of its reads.
- **PGA18, PGA19 and PGA20 are one library (PGPC_21_23), and the largest foreign share of each is from another of the three,** 0.10 to 0.15 %. Only PGA19 in PGA18 is not seen: 0.04 %, no more than people of other libraries have there.
- **The foreign reads come from the people who were prepared in the same library (1 January).** At the places of chromosome 20 where a person has the variant in both copies, the reads with the reference base were explained by the genotypes of the 17 others. In three libraries the largest shares always belong to people of the same library: PGA12 and PGA13 have 0.1 and 0.2 % of each other's reads, PGA14 and PGA15 0.3 and 0.4 %, PGA16, PGA17, PGA22 and PGA23 0.1 to 0.3 % from each of the three others. People of other libraries are at 0.1 % or less there. With the genotypes of the others moved by 500 places the pattern is gone. The names inside the files fit: PGPC_17_20 is the library of four people, 17 to 20, not of two. So these are reads given to the wrong person, not a mixed sample. In the library PGPC_5_to_11 (PGA5, PGA7 to PGA11) there are fewer, 0.04 to 0.10 % in all, too few to say from whom. PGA21, alone in its library, has none.
- **Twelve more have finished (PGA5, PGA7 to PGA11, PGA13, PGA14, PGA17, PGA18, PGA22, PGA23); the report finds nothing unusual in any.** In three of them over 500 translocations rest on 5 reads or fewer, of which the report warns since `3a2d31a`: PGA7 (1,376 of 1,432), PGA5 (1,036 of 1,074) and PGA22 (760 of 808). Use only those with many reads there; 34, 29 and 36 have 12 or more. The other nine have 46 to 213.
- **PGA10 has the least depth, 19.9, and only 55 % of its bases have 20 reads or more**, so more variants are missed there. The six of the library PGPC_5_to_11 have 25 to 27 % copies and a depth of 20 to 25.
- **PGA10 shows 0.71 copies of Y, but this is probably not a loss of Y in a part of the cells.** Then the two copies of the region that X and Y share would be read unequally, about 59 to 41. They are read as equally as in five other men (339 places, the larger share 0.57 in the mean, 0.59 expected by chance alone). The reason for the low value was not found.
- **PGA18 has 5.4 % reads that fit nowhere, mostly phiX,** the virus whose DNA is added for sequencing: 72 % of 50,000 such reads have a stretch of 31 bases of it. No harm to the calls.
- **PGA21 is usable.** The report finds nothing unusual in the library, and the reads are spread evenly (`at_dropout` 1.1 %). Its depth is 26.4 where PGA6 has only 17.5.
- **PGA2 is usable; its reads that are not aligned are bacteria of the mouth.** 6.4 % of the reads fit nowhere, nearly always both of a pair. Of 60 random ones 46 had a hit at NCBI: 9 are phiX, which is added for sequencing, and nearly all others bacteria that live in the mouth (Prevotella, Neisseria, Haemophilus, Treponema, Rothia) or their phages. So the sample was very probably saliva. The human depth of 30.4 is without them.
- **PGA4 is usable, with the best depth so far, 42.** The report finds nothing unusual. 148 translocations pass, 123 of them with 5 reads or fewer and 23 with 12 or more. No second person's DNA is seen: 0.040 % reads with the reference base against 0.005 % errors, measured as below.
- **PGA12 is usable.** The report finds nothing unusual. 256 translocations pass, 209 of them with 5 reads or fewer and 39 with 12 or more: prefer those with many reads. It has half as many foreign reads as PGA15: 0.124 % reads with the reference base against 0.002 % errors, measured as below.
- **PGA15 is usable, but of its translocations only those with many reads.** 796 pass, 740 of them with 5 reads or fewer and 38 with 12 or more; since `3a2d31a` the report would warn of this, at the commit of this run it says "nothing unusual". About one read in two hundred is from another person: 0.246 % reads with the reference base against 0.001 % errors, measured as below, about as in PGA16 and HG005, and no harm to the calls. They come from the person prepared together with this one, see below.
- **PGA2 has fewer structural variants than PGA21 because its reads are shorter** (100 bases, PGA21 has 151); that is the likely reason, not tested. Only the insertions and deletions under 300 bases are fewer, 7,445 against 12,161; the longer ones are 3,561 and 3,415. Compare these counts only between genomes with reads of the same length.
- The report warns that PGA2 has few reads where G and C are frequent (`gc_dropout` 3.4, PGA21 0.8), so variants may be missed there.
- **PGA16: use its small variants and its other structural variants, but not its translocations.** 26,771 pass, against 18 in PGA2, 123 in PGA21 and 54 in HG005. Nearly all are false: half of them rest on 3 pairs of reads or fewer, they lie all over the genome, and its library has many pairs that were joined by chance (2.3 % of well placed pairs on a part of chromosome 20 have their mate on another chromosome; HG005 0.5 %, PGA2 0.4 %, PGA21 0.9 %, PGA6 1.7 %). 25,594 rest on 5 reads or fewer, in PGA2 2 and in PGA21 77; since `3a2d31a` the report warns from 500 on. With 12 or more reads as support 45 are left, HG005 has 41. PGA6 has 896 for the same reason, 26 with this support. The 16,532 other structural variants of PGA16 are as many as in PGA21. The report says "nothing unusual" for this library: it does not look at this.
- **The 1.83 copies of X in PGA16 are not a loss of X in a part of the cells.** Then the two copies would be read unequally often, about 45 to 55; on X they are read as equally as on chromosomes 8 and 20 (42,549 places). The reason for the low value was not found; the other women have 1.90 to 2.02.
- **Second person's DNA: none seen in PGA21, at most a trace in PGA2, about one read in a hundred in PGA16.** Measured on chromosome 20 where both copies carry a variant, with good bases only: reads with the reference base against reads with one of the two other bases, which can only be errors. PGA21 0.011 % and 0.005 %, PGA2 0.033 % and 0.007 %, PGA16 0.222 % and 0.002 %. HG005, whose variants fit its truth set, has 0.263 % and 0.005 %, so this amount does no harm to the calls. Libraries read together can exchange so few reads; whether that is the reason was not tested. The column of the table is a rougher count over all bases; seven other genomes, HG002, HG005 and four of the UK among them, have 0.23 to 0.44 % there.
- The library inside the file of PGA21 is called PGPC_24, another number than the site's; that of PGA2 is PGPC_2, that of PGA16 PGPC_17_20, its sample PGPC_17. The site's number counts; join nothing by the name inside.

## 2026-12-29 — `rna` without the filter for low base quality on two libraries that lose many reads to it: the tongue agrees better with ENCODE, the fibroblasts AG04450 the same or a trace worse

<a id="rna-no-filter"></a>
`rna` at `9b8e4fb` with `max_low_quality=100`, 8 cores, jobs 7060595 (2 h 10 min) and 7060596 (3 h 32 min). The first runs are those of [KronGenome's list](#rna-krongenome) at `a279c26`, where a read is left out when more than 40 % of its bases are of low quality. ENCODE's column is its own table of the same replicate.

| Library | Filter | Pairs kept | In one place, of the raw reads | Within a factor of 2 of ENCODE | Within a factor of 1.25 of ENCODE | Genes with 10 or more counts |
|---|---|---|---|---|---|---|
| tongue ENCSR000AFL, replicate 1 | on | 49.7 M | 67.3 % | 87.2 % | 43.2 % | 14,782 |
| | off | 67.4 M | 88.4 % | 90.2 % | 48.0 % | 15,025 |
| tongue ENCSR000AFL, replicate 2 | on | 61.8 M | 74.6 % | 93.2 % | 52.4 % | 15,302 |
| | off | 76.1 M | 88.2 % | 95.1 % | 69.0 % | 15,553 |
| AG04450 ENCSR000COO, replicate 1 | on | 101.4 M | 79.4 % | 97.5 % | 82.2 % | 13,707 |
| | off | 115.7 M | 87.3 % | 97.4 % | 82.1 % | 13,831 |
| AG04450 ENCSR000COO, replicate 2 | on | 85.9 M | 65.3 % | 97.3 % | 81.7 % | 13,589 |
| | off | 114.2 M | 77.2 % | 97.1 % | 78.7 % | 13,770 |

- **The replicates agree as before.** `check_run.py`: 0.877 with the filter and 0.873 without it for the tongue, 0.981 and 0.979 for AG04450. Within a factor of 2 of each other: 73.3 and 73.5 % of the expressed protein coding genes of the tongue, 98.7 and 98.5 % of AG04450.
- **Every library gains places:** 8 to 21 of 100 raw reads more, and 1 to 2 % more genes with 10 or more counts.
- **The one number that falls by more than a trace** is replicate 2 of AG04450 within a factor of 1.25 of ENCODE, 81.7 to 78.7 %. It is the replicate that lost the most to the filter, 28 % of its pairs. The cause was not looked up.
- **The verdicts stay,** "with care" for the tongue and "use" for AG04450; the tongue loses the remark that we place too few reads.
- Two experiments are few, and both were chosen because they lose much. What changes in a normal library, which loses 6.6 % in the median, was not tested; less can change there.

## 2026-12-29 — salmon with its temporary file on the node's own disk: never slower in two libraries, and once an hour quicker, when the shared storage was slow

Job 7060347, one node, `rna_quantify.sh` of `rna` at `a279c26`, 8 cores for each run. Both kinds of a library ran at the same time; "shared" keeps the temporary file in the results folder, as now.

| Library | Own disk | Shared storage | Reading back, own disk | Reading back, shared |
|---|---|---|---|---|
| ENCSR000AFD, replicate 2 | 721 s | 4,912 s | 8 s | 3,501 s |
| ENCSR000AFG, replicate 1 | 705 s | 739 s | 9 s | 29 s |

- **The tables are the same,** byte for byte, in all four runs and in the earlier runs of both libraries.
- **What the own disk saves is the bad hours of the shared storage, not a fixed share.** In 139 finished libraries reading back took 1.2 minutes in the median and up to 154 minutes, 19 hours together.
- Two libraries on one node are few. What a node with a small or full own disk does was not tested.

## 2026-12-28 — `rna` on SK-MEL-5 cells with the lead's changed oxo-flow, ENCSR291DJH: no false error, no step put back by mistake, the same results

`rna` at `a279c26`, 8 cores, job 7057704, beside the run of 27 December with the released oxo-flow at the same commit. This is the run in which the released version took waiting steps for stuck ones. The change is offered to its makers as [pull request 1846](https://github.com/Traitome/oxo-flow/pull/1846).

| | Released oxo-flow | Changed oxo-flow |
|---|---|---|
| False errors "never spawned a child process" | 3 | 0 |
| Steps put back into the queue by mistake | 1 | 0 |
| Longest wait of the step `matrix` | put back after 1,024 s | 2,050 s, left alone |
| Messages about a harmless wait | 234 | 451 |
| Time | 2 h 25 min | 3 h 53 min |

- **All 23 tables and tracks are the same, byte for byte.** Only the quality report and the logs and run information of `salmon` differ.
- **The times say nothing about the change:** most of the difference is `salmon`, which read its file slowly on that node.
- **Two smaller trials before it,** `rna` on ENCSR071ZMO and `ends` on ENCSR472ETC, had no false error and the same results either.
- **Not tested:** no step really got stuck, so whether such a step is still found is not known from these runs.
- **A fault in the quality report of `rna`, found here:** the plot of the coverage along the genes shows only one library of a run, by chance, under the name `qualimap`, since the files of all libraries lie in folders of that name. The lead knows it. No table, track or verdict is affected.

## 2026-12-27 — two eCLIP libraries of 2015 without the filter for low base quality, and one with the linkers cut: with both changes HNRNPK has 96.5 % of ENCODE's places, before 93.1 %, and TARDBP 96.1 %, before 92.1 %

<a id="eclip-2015"></a>
Each run changes one thing against batch 1 (`ends` at `2ce7b9e`, filter on, linkers not cut). Without the filter: the same commit with `max_low_quality=100`, job 7055103, 21 min with 8 cores for both experiments with their inputs, compared by 7055104 and 7055105. With the linkers cut: `f036c25`, filter on, job 7055425, 11 min, compared by 7055426. With both: `505e89c`, where both are the default, jobs 7055953 (HNRNPK, 11 min) and the workers' list (TARDBP, 15 min), compared by 7055954 and 7056162. Shares over both replicates and strands of chromosome 1.

| Experiment | Run | ENCODE's places that we have | Our places that ENCODE has | Raw reads with one place, replicates 1 and 2 | Crosslinks counted |
|---|---|---|---|---|---|
| HNRNPK, ENCSR268ETU | batch 1 | 93.1 % | 88.4 % | 41.0 %, 43.7 % | 2.67 M, 4.11 M |
| HNRNPK, ENCSR268ETU | linkers cut | 94.1 % | 88.1 % | 41.7 %, 44.2 % | 2.72 M, 4.16 M |
| HNRNPK, ENCSR268ETU | without the filter | 95.6 % | 85.9 % | 43.3 %, 46.5 % | 2.82 M, 4.38 M |
| **HNRNPK, ENCSR268ETU** | **both** | **96.5 %** | 85.6 % | 44.1 %, 47.0 % | 2.87 M, 4.43 M |
| TARDBP, ENCSR584TCR | batch 1 | 92.1 % | 89.5 % | 36.8 %, 40.1 % | 3.17 M, 4.01 M |
| TARDBP, ENCSR584TCR | without the filter | 94.8 % | 87.1 % | 39.1 %, 42.7 % | 3.38 M, 4.27 M |
| **TARDBP, ENCSR584TCR** | **both** | **96.1 %** | 87.7 % | 39.6 %, 43.1 % | 3.42 M, 4.31 M |

- **The places won without the filter look real.** On chromosome 1, those that only the run without it has lie near the motif of the protein nearly as often as those that both have: HNRNPK (`CCC`) 49 and 45 % against 47 and 44 %, input 20 %; TARDBP (`TGTGT`) 14 and 15 % against 17 and 18 %, input 5 %. No place is lost.
- **The linkers cut:** the places won have the motif as often as the others (47 and 45 %), those that are gone less often (37 and 36 %). The input does not change (4.29 million crosslinks in both).
- **Both together add up:** the two gains are 1.0 and 2.5 points alone, 3.4 together. The places won by cutting the linkers, after the filter is off, have the motif as often as the others (47 and 45 %). That is the level of the libraries of later years in batch 1, 96 to 98 %.
- Fewer of our places are ENCODE's, since we now have more than it.
- **Not tested:** libraries of later years without the filter.

## 2026-12-27 — eCLIP for KronGenome, batch 1, ten of 246 experiments: 96 to 98 % of ENCODE's places in eight, 92 to 93 % in two libraries of 2015; linkers are left in the libraries with paired reads, so these will run again

<a id="eclip-krongenome"></a>
`ends` at `2ce7b9e`, ten experiments with their inputs in one run with 16 cores: 7052457 reached its limit of 3 h with all alignments done, 7054276 finished it in 1 h 40 min; 4 h 40 min together, 25 GB. Compared with ENCODE's BAM files by jobs 7054853 to 7054862. `check_run.py` says "use" for all.

| Experiment | Crosslinks counted, replicates 1 and 2 | Input | Copies by the barcode | On the strand of the gene | ENCODE's places that we have | Our places that ENCODE has | Correlation, lowest and highest | Motif within 10 bases, places with 3 or more (input) | Strong places found again in the other replicate (control) |
|---|---|---|---|---|---|---|---|---|---|
| TARDBP, K562, ENCSR584TCR | 3.2 M, 4.0 M | 4.4 M | 4 %, 3 % | 98 %, 98 % | 92 to 92 % | 89 to 90 % | 0.93 to 1.00 | TGTGT: 47 % (3 %) | 97 %, 96 % (5 %) |
| TARDBP, HepG2, ENCSR187VEQ | 20.9 M, 15.9 M | 17.8 M | 18 %, 10 % | 97 %, 96 % | 97 to 98 % | 87 to 89 % | 0.72 to 1.00 | TGTGT: 67 % (4 %) | 99 %, 98 % (1 %) |
| HNRNPK, K562, ENCSR953ZOA | 10.1 M, 16.3 M | 16.1 M | 45 %, 17 % | 96 %, 97 % | 97 to 97 % | 93 to 94 % | 0.55 to 0.97 | CCC: 59 % (21 %) | 98 %, 95 % (9 %) |
| HNRNPK, K562, ENCSR268ETU | 2.7 M, 4.1 M | 4.3 M | 1 %, 1 % | 96 %, 97 % | 93 to 93 % | 87 to 89 % | 0.44 to 0.68 | CCC: 73 % (21 %) | 94 %, 96 % (7 %) |
| RBFOX2, K562, ENCSR756CKJ | 16.6 M, 9.2 M | 17.5 M | 14 %, 25 % | 98 %, 98 % | 97 to 98 % | 89 to 91 % | 0.60 to 0.99 | GCATG: 8 % (1 %) | 92 %, 92 % (54 %) |
| QKI, K562, ENCSR366YOG | 2.6 M, 6.2 M | 20.4 M | 92 %, 68 % | 98 %, 98 % | 97 to 97 % | 91 to 92 % | 0.57 to 0.94 | ACTAA: 17 % (2 %) | 93 %, 91 % (28 %) |
| PUM2, K562, ENCSR661ICQ | 2.4 M, 6.2 M | 26.7 M | 77 %, 47 % | 98 %, 97 % | 97 to 98 % | 89 to 90 % | 0.78 to 0.95 | TGTA: 32 % (10 %) | 88 %, 95 % (15 %) |
| PTBP1, K562, ENCSR981WKN | 4.1 M, 6.8 M | 17.8 M | 2 %, 2 % | 98 %, 97 % | 96 to 96 % | 91 to 92 % | 0.93 to 0.97 | TTCTT: 20 % (6 %) | 96 %, 97 % (25 %) |
| HNRNPL, HepG2, ENCSR724RDN | 16.0 M, 11.0 M | 22.4 M | 9 %, 11 % | 97 %, 97 % | 96 to 97 % | 87 to 88 % | 0.78 to 0.90 | ACACA: 30 % (1 %) | 78 %, 80 % (7 %) |
| HNRNPU, adrenal gland, ENCSR368GER | 9.4 M, 9.7 M | 20.0 M | 7 %, 35 % | 98 %, 97 % | 97 to 98 % | 86 to 89 % | 0.36 to 0.43 | no motif | 100 %, 81 %, few places (53 %) |

- **Not the final tracks for the libraries with paired reads.** Every one of the 16 antibody libraries with paired reads has linkers that `ends` does not cut yet; the lead found them and counts 3 to 10 % of all their pairs as lost by this, in the nine inputs at most 0.07 %. They are cut since `f036c25`. The two experiments with single reads, ENCSR187VEQ and ENCSR953ZOA, are not affected by it.
- **The two with 92 to 93 % are ENCSR584TCR and ENCSR268ETU, libraries of 2015.** There the filter for low base quality removes 16 to 18 % of the reads; in ENCSR981WKN 8 %, in the other paired ones 1 to 3 %. In replicate 1 of ENCSR268ETU, of the reads that ENCODE has and we lack, 31 % fell to this filter, 11 % had more than 5 `N`, and 47 % were not aligned; a fifth of those keep a linker (job 7055102). A run without the filter, and one with the linkers cut: [the entry above](#eclip-2015).
- **The motifs are there** in all nine experiments whose protein has one: at the strong places 8 to 24 times as often as in the input for TARDBP, RBFOX2, QKI and HNRNPL, about 3 times for HNRNPK, PUM2 and PTBP1.
- **The replicates agree, although `replicates_agree` of `check_run.py` was low** (since `b242851` it measures as described here). That number is a rank correlation over the windows of 100 bases on chromosome 1 with 10 crosslinks per million or more; an eCLIP library has only 37 to 994 of them, most just above the limit, so their order is mostly chance. It gives 0.17 for HNRNPL and nothing for HNRNPU. The last column asks instead: of the strong windows of one replicate, how many have at least half that level in the other? 78 to 100 %. In the control, the library of an unrelated protein, it is 1 to 54 %. HNRNPL is the lowest with 78 and 80 %, not looked at further. The controls of RBFOX2 and HNRNPU are high, so there the number says less.
- **HNRNPU has the lowest correlation with ENCODE, 0.36 to 0.43 on all four strands, though 97 to 98 % of the places are there.** Its crosslinks are spread thinly, 1.04 to 1.06 for each place on chromosome 1. Nearly every place has a count of 1, so there is little to correlate; this is probably the reason, it was not tested. The places agree to the base: moved by one base, the correlation is -0.62 or lower.
- In the other libraries the correlation is low on single strands only, 0.44 at the lowest. In earlier runs that came from small RNA genes; here it was not looked at.
- QKI and PUM2 have many copies, up to 92 %; their crosslinks counted are still 2.4 to 6.2 million.

## 2026-12-27 — RNA-seq for KronGenome, all 232 experiments: 87 to 98 % of the expressed genes within a factor of 2 of ENCODE, except the umbilical cord ENCSR000AFM, whose replicate 2 is mostly DNA, and the ascending aorta ENCSR719PXC (86 %), whose RNA is badly broken; of the brain ENCSR274JRR only the larger of two unlike libraries is used; the fat ENCSR686JJB also holds stomach, the prostate ENCSR495HDM testis; the "thyroid gland" ENCSR000AFK is no thyroid, the "alveolar epithelium" ENCSR897KTO is fibroblasts, and the "cardiac myocytes" ENCSR000AAH have no genes of heart muscle

<a id="rna-krongenome"></a>
`rna` at `a279c26`, 8 cores and 64 GB for each experiment, jobs 7052589 and 7052590, one shared list. The verdict is that of `scripts/check_run.py` at `51d3937`, with which all were checked again on 29 December, see [below](#rna-recheck). "Expressed" means 1 TPM or more in one of the two. In brackets the control: the same table of ENCODE beside an unrelated RNA, the reference sample A of SEQC.

| Experiment | Library | Fragments | In one place, of the raw reads | Ribosomal | Strand by ENCODE; measured | Within a factor of 2 of ENCODE (control) | Time | Verdict |
|---|---|---|---|---|---|---|---|---|
| ENCSR071ZMO, kidney | polyA, pairs | 42.6 M | 81.2 % | 10.4 % | reverse; reverse, 1.3 % forward | 94.8 % (45.1 %) | 37 min | use |
| ENCSR313COD, upper lobe of left lung | total, pairs | 46.1 M | 92.8 % | 12.1 % | reverse; reverse, 2.2 % forward | 95.7 % (44.6 %) | 31 min | use |
| ENCSR314LXG, Karpas-422, replicate 1 | total, pairs | 69.3 M | 89.3 % | 6.0 % | reverse; reverse, 2.6 % forward | 94.2 % (40.7 %) | 77 min for both | use |
| ENCSR314LXG, Karpas-422, replicate 2 | total, pairs | 77.2 M | 91.9 % | 13.0 % | reverse; reverse, 2.2 % forward | 95.0 % (35.5 %) | 77 min for both | use |
| ENCSR357XTU, natural killer cell | total, pairs | 226.8 M | 79.1 % | 8.6 % | reverse; reverse, 2.1 % forward | 97.4 % (33.6 %) | 125 min | with care |
| ENCSR429EGC, endothelial cell | total, single reads | 87.0 M | 82.4 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.8 % (44.7 %) | 32 min | use |
| ENCSR500UOD, mesodermal cell | polyA, pairs | 67.1 M | 46.1 % | 10.5 % | reverse; reverse, 0.7 % forward | 97.6 % (58.1 %) | 82 min | use |
| ENCSR725TPW, ovary | polyA, pairs | 100.2 M | 81.4 % | 0.3 % | reverse; reverse, 4.6 % forward | 97.8 % (45.5 %) | 82 min | use |
| ENCSR876TAN, left ventricle myocardium superior | total, single reads | 43.5 M | 84.7 % | 0.2 % | reverse; reverse, 1.8 % forward | 96.8 % (40.3 %) | 24 min | use |
| ENCSR916YUR, dendritic cell | total, pairs | 28.3 M | 87.1 % | 1.2 % | forward; forward, 98.3 % forward | 95.9 % (23.3 %) | 38 min | use |
| ENCSR255NYQ, SK-N-DZ (nuclear fraction), replicate 1 | polyA, pairs | 78.4 M | 62.0 % | 0.1 % | reverse; reverse, 1.7 % forward | 95.9 % (40.5 %) | 122 min for both | use |
| ENCSR255NYQ, SK-N-DZ (nuclear fraction), replicate 2 | polyA, pairs | 88.1 M | 76.3 % | 0.2 % | reverse; reverse, 2.0 % forward | 95.7 % (40.1 %) | 122 min for both | use |
| ENCSR128CYL, Panc1 | total, single reads | 68.6 M | 71.8 % | 0.3 % | reverse; reverse, 2.1 % forward | 96.9 % (51.4 %) | 43 min | use |
| ENCSR274JRR, brain | polyA, pairs | 44.2 M | 90.5 % | 4.6 % | reverse; reverse, 1.0 % forward | 86.9 % (45.6 %) | 30 min | no, use the next row |
| ENCSR274JRR, brain, only the larger library | polyA, pairs | 28.5 M | 89.4 % | 3.2 % | reverse; reverse, 0.9 % forward | 97.7 % (45.6 %) | 24 min | use |
| ENCSR648KDM, PC-3 | total, single reads | 67.5 M | 69.1 % | 0.2 % | reverse; reverse, 3.0 % forward | 96.7 % (47.9 %) | 31 min | use |
| ENCSR698RPL, HCT116 | total, single reads | 54.2 M | 68.0 % | 0.2 % | reverse; reverse, 2.5 % forward | 96.8 % (56.6 %) | 26 min | use |
| ENCSR877FRY, glutamatergic neuron | total, single reads | 82.4 M | 84.1 % | 0.1 % | reverse; reverse, 2.7 % forward | 96.3 % (38.1 %) | 33 min | use |
| ENCSR919MZM, endometrial microvascular endothelial cells, replicate 1 | total, pairs | 88.0 M | 86.4 % | 7.4 % | reverse; reverse, 0.6 % forward | 94.4 % (46.6 %) | 79 min for both | use |
| ENCSR919MZM, endometrial microvascular endothelial cells, replicate 2 | total, pairs | 74.6 M | 84.6 % | 5.3 % | reverse; reverse, 0.6 % forward | 93.0 % (45.4 %) | 79 min for both | use |
| ENCSR000AFM, umbilical cord, replicate 1 | total, pairs | 12.3 M | 63.4 % | 0.1 % | reverse; reverse, 1.1 % forward | 89.2 % (34.8 %) | 109 min for both | use only this one |
| ENCSR000AFM, umbilical cord, replicate 2 | total, pairs | 171.1 M | 83.5 % | 0.0 % | reverse; reverse, 42.3 % forward | 88.2 % (33.2 %) | 109 min for both | **no**, mostly DNA |
| ENCSR000COW, H1 (nuclear fraction) | polyA, pairs | 104.1 M | 78.2 % | 1.1 % | reverse; reverse, 2.1 % forward | 95.4 % (39.1 %) | 66 min | use |
| ENCSR000COP, BJ, replicate 1 | polyA, pairs | 107.4 M | 81.5 % | 2.1 % | reverse; reverse, 0.7 % forward | 97.1 % (43.6 %) | 117 min for both | use |
| ENCSR000COP, BJ, replicate 2 | polyA, pairs | 106.6 M | 77.0 % | 1.2 % | reverse; reverse, 0.6 % forward | 96.3 % (41.4 %) | 117 min for both | use |
| ENCSR000CPB, endothelial cell of umbilical vein (nuclear fraction), replicate 3 | polyA, pairs | 118.1 M | 81.2 % | 1.0 % | reverse; reverse, 1.7 % forward | 96.7 % (36.5 %) | 113 min for both | use |
| ENCSR000CPB, endothelial cell of umbilical vein (nuclear fraction), replicate 4 | polyA, pairs | 111.7 M | 84.4 % | 1.1 % | reverse; reverse, 1.6 % forward | 96.9 % (37.5 %) | 113 min for both | use |
| ENCSR000CPE, HepG2, replicate 1 | polyA, pairs | 124.2 M | 82.5 % | 4.3 % | reverse; reverse, 1.3 % forward | 97.3 % (43.6 %) | 125 min for both | use |
| ENCSR000CPE, HepG2, replicate 2 | polyA, pairs | 121.2 M | 83.5 % | 4.0 % | reverse; reverse, 1.4 % forward | 97.4 % (43.3 %) | 125 min for both | use |
| ENCSR000CPJ, keratinocyte (nuclear fraction), replicate 3 | polyA, pairs | 103.9 M | 74.1 % | 2.5 % | reverse; reverse, 1.7 % forward | 97.0 % (41.1 %) | 121 min for both | use |
| ENCSR000CPJ, keratinocyte (nuclear fraction), replicate 4 | polyA, pairs | 120.0 M | 80.3 % | 2.2 % | reverse; reverse, 1.5 % forward | 97.2 % (39.8 %) | 121 min for both | use |
| ENCSR828TEI, myotube | total, pairs | 208.5 M | 74.4 % | 11.2 % | reverse; reverse, 2.0 % forward | 91.4 % (43.6 %) | 144 min | use |
| ENCSR000COO, AG04450, replicate 1 | polyA, pairs | 117.9 M | 79.4 % | 3.4 % | reverse; reverse, 0.9 % forward | 97.5 % (42.7 %) | 156 min for both | use |
| ENCSR000COO, AG04450, replicate 2 | polyA, pairs | 119.4 M | 65.3 % | 2.7 % | reverse; reverse, 0.8 % forward | 97.3 % (45.5 %) | 156 min for both | use |
| ENCSR000CPM, fibroblast of lung, replicate 1 | polyA, pairs | 132.1 M | 84.8 % | 0.7 % | reverse; reverse, 0.3 % forward | 96.9 % (46.0 %) | 128 min for both | use |
| ENCSR000CPM, fibroblast of lung, replicate 2 | polyA, pairs | 135.6 M | 83.6 % | 0.7 % | reverse; reverse, 0.4 % forward | 97.1 % (40.7 %) | 128 min for both | use |
| ENCSR000CPP, HeLa-S3 (cytosolic fraction), replicate 1 | polyA, pairs | 121.1 M | 80.1 % | 3.3 % | reverse; reverse, 0.8 % forward | 96.4 % (43.2 %) | 133 min for both | use |
| ENCSR000CPP, HeLa-S3 (cytosolic fraction), replicate 2 | polyA, pairs | 104.5 M | 81.9 % | 2.1 % | reverse; reverse, 0.6 % forward | 95.0 % (41.0 %) | 133 min for both | use |
| ENCSR292TAP, neural cell, replicate 1 | polyA, pairs | 41.6 M | 84.4 % | 0.0 % | reverse; reverse, 1.7 % forward | 96.3 % (34.2 %) | 53 min for both | use |
| ENCSR292TAP, neural cell, replicate 2 | polyA, pairs | 38.3 M | 75.0 % | 0.0 % | reverse; reverse, 1.7 % forward | 95.9 % (34.8 %) | 53 min for both | use |
| ENCSR000CTQ, IMR-90, replicate 1 | polyA, pairs | 108.7 M | 79.4 % | 0.4 % | reverse; reverse, 0.9 % forward | 96.7 % (48.9 %) | 171 min for both | use |
| ENCSR000CTQ, IMR-90, replicate 2 | polyA, pairs | 73.7 M | 81.0 % | 0.4 % | reverse; reverse, 0.7 % forward | 96.3 % (45.8 %) | 171 min for both | use |
| ENCSR000CTV, B cell, replicate 1 | polyA, pairs | 76.6 M | 78.7 % | 0.1 % | reverse; reverse, 1.9 % forward | 96.3 % (33.2 %) | 88 min for both | use |
| ENCSR000CTV, B cell, replicate 2 | polyA, pairs | 93.1 M | 78.2 % | 0.1 % | reverse; reverse, 2.0 % forward | 96.1 % (32.3 %) | 88 min for both | use |
| ENCSR000CUC, CD14-positive monocyte, replicate 1 | polyA, pairs | 119.1 M | 77.8 % | 0.1 % | reverse; reverse, 1.5 % forward | 96.4 % (30.7 %) | 142 min for both | use |
| ENCSR000CUC, CD14-positive monocyte, replicate 2 | polyA, pairs | 83.9 M | 80.9 % | 0.1 % | reverse; reverse, 1.2 % forward | 94.6 % (24.2 %) | 142 min for both | use |
| ENCSR067UNX, HT1080 (nuclear fraction), replicate 1 | polyA, pairs | 100.0 M | 84.6 % | 0.0 % | reverse; reverse, 1.4 % forward | 96.4 % (45.1 %) | 97 min for both | use |
| ENCSR067UNX, HT1080 (nuclear fraction), replicate 2 | polyA, pairs | 100.4 M | 87.3 % | 0.0 % | reverse; reverse, 1.5 % forward | 97.0 % (45.6 %) | 97 min for both | use |
| ENCSR000CTO, MCF-7 (nuclear fraction), replicate 3 | polyA, pairs | 148.4 M | 86.0 % | 0.1 % | reverse; reverse, 2.5 % forward | 97.2 % (36.0 %) | 32 min after a restart for both | use |
| ENCSR000CTO, MCF-7 (nuclear fraction), replicate 4 | polyA, pairs | 141.7 M | 85.7 % | 0.2 % | reverse; reverse, 2.5 % forward | 97.3 % (36.5 %) | 32 min after a restart for both | use |
| ENCSR291DJH, SK-MEL-5 (cytosolic fraction), replicate 1 | polyA, pairs | 95.2 M | 86.6 % | 0.0 % | reverse; reverse, 0.6 % forward | 96.0 % (51.7 %) | 146 min for both | use |
| ENCSR291DJH, SK-MEL-5 (cytosolic fraction), replicate 2 | polyA, pairs | 86.8 M | 87.8 % | 0.1 % | reverse; reverse, 0.6 % forward | 96.1 % (53.1 %) | 146 min for both | use |
| ENCSR000CTM, A549 (nuclear fraction), replicate 3 | polyA, pairs | 184.5 M | 90.0 % | 0.1 % | reverse; reverse, 1.4 % forward | 94.7 % (33.0 %) | 88 min after a restart for both | use |
| ENCSR000CTM, A549 (nuclear fraction), replicate 4 | polyA, pairs | 101.9 M | 88.6 % | 0.1 % | reverse; reverse, 1.6 % forward | 95.4 % (38.6 %) | 88 min after a restart for both | use |
| ENCSR102TQN, esophagus | polyA, pairs | 162.3 M | 65.7 % | 2.1 % | reverse; reverse, 6.4 % forward | 96.9 % (33.4 %) | 53 min after a restart | use |
| ENCSR146ZKR, adrenal gland | polyA, pairs | 220.3 M | 64.4 % | 6.5 % | reverse; reverse, 6.1 % forward | 96.1 % (41.6 %) | 68 min after a restart | use |
| ENCSR278UYN, lung | polyA, pairs | 213.0 M | 79.2 % | 0.2 % | reverse; reverse, 5.7 % forward | 97.5 % (48.4 %) | 254 min | use |
| ENCSR396GIH, sigmoid colon | polyA, pairs | 174.4 M | 70.8 % | 1.4 % | reverse; reverse, 5.1 % forward | 97.5 % (53.9 %) | 179 min | use |
| ENCSR439SPU, heart right ventricle | polyA, pairs | 246.1 M | 79.1 % | 2.8 % | reverse; reverse, 5.6 % forward | 97.4 % (36.4 %) | 161 min | use |
| ENCSR593AMV, ectodermal cell | polyA, pairs | 145.1 M | 61.0 % | 4.5 % | reverse; reverse, 1.1 % forward | 97.7 % (47.8 %) | 122 min | use |
| ENCSR629VMZ, pancreas | polyA, pairs | 123.7 M | 47.8 % | 2.1 % | reverse; reverse, 7.4 % forward | 96.6 % (32.1 %) | 93 min after a restart | use |
| ENCSR675YAS, right cardiac atrium | polyA, pairs | 173.8 M | 74.4 % | 2.9 % | reverse; reverse, 6.7 % forward | 97.4 % (38.6 %) | 156 min | use |
| ENCSR686JJB, adipose tissue | polyA, pairs | 130.9 M | 80.2 % | 1.1 % | reverse; reverse, 8.7 % forward | 97.4 % (43.9 %) | 150 min | do not use |
| ENCSR910QOX, spleen | polyA, pairs | 110.7 M | 74.1 % | 4.5 % | reverse; reverse, 6.7 % forward | 96.9 % (45.3 %) | 98 min | use |
| ENCSR000CTR, SK-N-SH (cytosolic fraction), replicate 3 | polyA, pairs | 241.1 M | 79.9 % | 0.8 % | reverse; reverse, 0.9 % forward | 96.5 % (46.8 %) | 454 min for both | use |
| ENCSR000CTR, SK-N-SH (cytosolic fraction), replicate 4 | polyA, pairs | 231.0 M | 79.5 % | 1.0 % | reverse; reverse, 0.9 % forward | 96.8 % (43.0 %) | 454 min for both | use |
| ENCSR572EET, neuronal stem cell | polyA, pairs | 209.6 M | 90.2 % | 1.9 % | reverse; reverse, 1.1 % forward | 97.8 % (49.1 %) | 39 min after a restart | use |
| ENCSR625QJI, NCI-H460 (nuclear fraction), replicate 1 | polyA, pairs | 117.8 M | 69.2 % | 0.1 % | reverse; reverse, 1.2 % forward | 92.9 % (45.3 %) | 221 min for both | use |
| ENCSR625QJI, NCI-H460 (nuclear fraction), replicate 2 | polyA, pairs | 89.7 M | 75.5 % | 0.1 % | reverse; reverse, 1.3 % forward | 94.1 % (44.5 %) | 221 min for both | use |
| ENCSR663WGC, mesenchymal stem cell | polyA, pairs | 203.8 M | 88.9 % | 1.3 % | reverse; reverse, 0.6 % forward | 97.5 % (47.2 %) | 38 min after a restart | use |
| ENCSR700BEW, mesendoderm | polyA, pairs | 211.1 M | 87.2 % | 2.7 % | reverse; reverse, 1.7 % forward | 97.4 % (48.1 %) | 181 min | use |
| ENCSR762CJN, trophoblast cell, replicate 1 | polyA, pairs | 174.0 M | 88.8 % | 1.2 % | reverse; reverse, 0.9 % forward | 97.3 % (48.6 %) | 186 min for both | use |
| ENCSR762CJN, trophoblast cell, replicate 2 | polyA, pairs | 201.0 M | 88.5 % | 1.2 % | reverse; reverse, 0.9 % forward | 97.4 % (49.0 %) | 186 min for both | use |
| ENCSR769LNJ, heart left ventricle | polyA, pairs | 111.6 M | 75.7 % | 5.1 % | reverse; reverse, 7.2 % forward | 96.8 % (31.8 %) | 75 min after a restart | use |
| ENCSR995BHD, aorta | polyA, pairs | 220.6 M | 46.2 % | 1.5 % | reverse; reverse, 6.9 % forward | 96.5 % (44.0 %) | 219 min | use |
| ENCSR618IQY, small intestine | polyA, pairs | 179.9 M | 68.6 % | 1.0 % | reverse; reverse, 5.3 % forward | 97.6 % (50.7 %) | 223 min after a restart | use |
| ENCSR738PHQ, HUES64 | polyA, pairs | 100.7 M | 33.1 % | 15.7 % | reverse; reverse, 0.8 % forward | 97.5 % (55.0 %) | 220 min after a restart | with care |
| ENCSR843HXR, psoas muscle | polyA, pairs | 365.2 M | 84.1 % | 0.6 % | reverse; reverse, 5.9 % forward | 97.7 % (38.3 %) | 244 min | use |
| ENCSR775KCE, thymus | polyA, pairs | 417.5 M | 78.8 % | 3.6 % | reverse; reverse, 7.2 % forward | 96.9 % (49.4 %) | 308 min | use |
| ENCSR995VZR, BLaER1 (nuclear fraction), replicate 1 | polyA, pairs | 242.2 M | 93.2 % | 0.1 % | reverse; reverse, 2.4 % forward | 97.5 % (36.1 %) | 335 min for both | with care |
| ENCSR995VZR, BLaER1 (nuclear fraction), replicate 2 | polyA, pairs | 236.2 M | 92.8 % | 0.1 % | reverse; reverse, 1.7 % forward | 97.7 % (43.3 %) | 335 min for both | with care |
| ENCSR000AAB, bladder microvascular endothelial cell, replicate 1 | total, pairs | 191.5 M | 84.8 % | 0.0 % | reverse; reverse, 1.1 % forward | 96.0 % (39.7 %) | 356 min for both | use |
| ENCSR000AAB, bladder microvascular endothelial cell, replicate 2 | total, pairs | 173.7 M | 77.7 % | 0.1 % | reverse; reverse, 1.1 % forward | 93.3 % (41.7 %) | 356 min for both | use |
| ENCSR000AAA, aortic smooth muscle cell, replicate 1 | total, pairs | 194.1 M | 79.2 % | 0.0 % | reverse; reverse, 1.3 % forward | 95.9 % (39.9 %) | 441 min for both | use |
| ENCSR000AAA, aortic smooth muscle cell, replicate 2 | total, pairs | 183.4 M | 66.1 % | 0.2 % | reverse; reverse, 1.3 % forward | 94.8 % (41.8 %) | 441 min for both | use |
| ENCSR000AEZ, heart, replicate 1 | total, pairs | 96.5 M | 82.5 % | 0.0 % | reverse; reverse, 1.5 % forward | 96.0 % (31.9 %) | 96 min for both | use |
| ENCSR000AEZ, heart, replicate 2 | total, pairs | 77.2 M | 83.0 % | 0.0 % | reverse; reverse, 1.5 % forward | 96.3 % (31.7 %) | 96 min for both | use |
| ENCSR000AAD, bronchial epithelial cell, replicate 1 | total, pairs | 180.1 M | 69.2 % | 0.1 % | reverse; reverse, 1.1 % forward | 93.7 % (39.2 %) | 132 min after a restart for both | use |
| ENCSR000AAD, bronchial epithelial cell, replicate 2 | total, pairs | 144.7 M | 81.8 % | 0.1 % | reverse; reverse, 1.5 % forward | 94.5 % (39.5 %) | 132 min after a restart for both | use |
| ENCSR000AEX, diencephalon, replicate 1 | total, pairs | 67.5 M | 88.6 % | 0.0 % | reverse; reverse, 1.4 % forward | 95.4 % (32.1 %) | 67 min after a restart for both | use |
| ENCSR000AEX, diencephalon, replicate 2 | total, pairs | 78.3 M | 88.1 % | 0.0 % | reverse; reverse, 1.7 % forward | 95.6 % (32.9 %) | 67 min after a restart for both | use |
| ENCSR000AAE, bronchial smooth muscle cell, replicate 1 | total, pairs | 175.7 M | 77.8 % | 0.1 % | reverse; reverse, 1.3 % forward | 93.2 % (38.9 %) | 298 min for both | use |
| ENCSR000AAE, bronchial smooth muscle cell, replicate 2 | total, pairs | 177.2 M | 79.8 % | 0.1 % | reverse; reverse, 1.6 % forward | 93.6 % (41.7 %) | 298 min for both | use |
| ENCSR000AEV, urinary bladder, replicate 1 | total, pairs | 110.7 M | 85.3 % | 0.9 % | reverse; reverse, 1.8 % forward | 96.7 % (33.6 %) | 165 min for both | only rep1 |
| ENCSR000AEV, urinary bladder, replicate 2 | total, pairs | 106.5 M | 79.4 % | 0.1 % | reverse; reverse, 1.1 % forward | 95.5 % (39.9 %) | 165 min for both | only rep1 |
| ENCSR000AAC, smooth muscle cell of bladder, replicate 1 | total, pairs | 195.9 M | 77.9 % | 0.1 % | reverse; reverse, 1.5 % forward | 94.3 % (40.6 %) | 347 min after a restart for both | use |
| ENCSR000AAC, smooth muscle cell of bladder, replicate 2 | total, pairs | 169.5 M | 83.2 % | 0.1 % | reverse; reverse, 1.3 % forward | 95.0 % (41.6 %) | 347 min after a restart for both | use |
| ENCSR000AAG, smooth muscle cell of the coronary artery, replicate 1 | total, pairs | 198.8 M | 65.5 % | 0.1 % | reverse; reverse, 1.3 % forward | 91.5 % (36.0 %) | 282 min for both | with care |
| ENCSR000AAG, smooth muscle cell of the coronary artery, replicate 2 | total, pairs | 184.4 M | 78.1 % | 0.1 % | reverse; reverse, 1.2 % forward | 95.1 % (42.2 %) | 282 min for both | with care |
| ENCSR000AAI, dermis blood vessel endothelial cell, replicate 1 | total, pairs | 184.8 M | 71.5 % | 0.1 % | reverse; reverse, 0.9 % forward | 96.3 % (41.5 %) | 258 min for both | use |
| ENCSR000AAI, dermis blood vessel endothelial cell, replicate 2 | total, pairs | 185.0 M | 72.3 % | 0.1 % | reverse; reverse, 1.0 % forward | 94.3 % (40.2 %) | 258 min for both | use |
| ENCSR000AEY, frontal cortex, replicate 1 | total, pairs | 140.2 M | 86.1 % | 0.0 % | reverse; reverse, 1.6 % forward | 94.0 % (30.4 %) | 154 min after a restart for both | use |
| ENCSR000AEY, frontal cortex, replicate 2 | total, pairs | 114.8 M | 87.6 % | 0.0 % | reverse; reverse, 1.7 % forward | 93.7 % (30.9 %) | 154 min after a restart for both | use |
| ENCSR000AFD, occipital lobe, replicate 1 | total, pairs | 90.8 M | 86.9 % | 0.0 % | reverse; reverse, 1.4 % forward | 94.8 % (32.0 %) | 28 min after a restart for both | use |
| ENCSR000AFD, occipital lobe, replicate 2 | total, pairs | 112.0 M | 87.2 % | 0.0 % | reverse; reverse, 1.2 % forward | 95.2 % (30.0 %) | 28 min after a restart for both | use |
| ENCSR000AFA, metanephros, replicate 1 | total, pairs | 95.5 M | 89.7 % | 0.0 % | reverse; reverse, 1.8 % forward | 96.3 % (39.9 %) | 71 min after a restart for both | only rep1 |
| ENCSR000AFA, metanephros, replicate 2 | total, pairs | 100.0 M | 86.6 % | 0.0 % | reverse; reverse, 1.1 % forward | 96.4 % (42.8 %) | 71 min after a restart for both | only rep1 |
| ENCSR000AFH, spinal cord, replicate 1 | total, pairs | 100.8 M | 88.3 % | 0.0 % | reverse; reverse, 1.3 % forward | 96.2 % (33.5 %) | 113 min for both | use |
| ENCSR000AFH, spinal cord, replicate 2 | total, pairs | 111.7 M | 88.0 % | 0.0 % | reverse; reverse, 1.2 % forward | 96.6 % (33.1 %) | 113 min for both | use |
| ENCSR000AFI, stomach, replicate 1 | total, pairs | 69.1 M | 90.9 % | 0.0 % | reverse; reverse, 2.1 % forward | 95.3 % (36.0 %) | 13 min after a restart for both | use |
| ENCSR000AFI, stomach, replicate 2 | total, pairs | 63.4 M | 91.4 % | 0.0 % | reverse; reverse, 1.3 % forward | 96.2 % (35.2 %) | 13 min after a restart for both | use |
| ENCSR015PUN, Right ventricle myocardium inferior | total, single reads | 45.0 M | 83.4 % | 0.2 % | reverse; reverse, 1.9 % forward | 96.9 % (41.3 %) | 43 min | use |
| ENCSR000AAF, endothelial cell of coronary artery, replicate 1 | total, pairs | 195.8 M | 81.8 % | 0.0 % | reverse; reverse, 1.1 % forward | 95.1 % (43.0 %) | 92 min after a restart for both | use |
| ENCSR000AAF, endothelial cell of coronary artery, replicate 2 | total, pairs | 207.9 M | 77.8 % | 0.1 % | reverse; reverse, 1.2 % forward | 95.0 % (42.8 %) | 92 min after a restart for both | use |
| ENCSR000AAM, pulmonary artery endothelial cell, replicate 1 | total, pairs | 158.7 M | 78.3 % | 0.1 % | reverse; reverse, 1.0 % forward | 95.9 % (42.3 %) | 29 min after a restart for both | use |
| ENCSR000AAM, pulmonary artery endothelial cell, replicate 2 | total, pairs | 193.8 M | 76.5 % | 0.0 % | reverse; reverse, 0.9 % forward | 95.8 % (44.0 %) | 29 min after a restart for both | use |
| ENCSR000AFE, parietal lobe, replicate 1 | total, pairs | 102.8 M | 90.7 % | 0.0 % | reverse; reverse, 1.5 % forward | 95.2 % (29.9 %) | 158 min after a restart for both | use |
| ENCSR000AFE, parietal lobe, replicate 2 | total, pairs | 102.3 M | 87.4 % | 0.0 % | reverse; reverse, 1.3 % forward | 95.7 % (33.6 %) | 158 min after a restart for both | use |
| ENCSR000AFF, skeletal muscle tissue, replicate 1 | total, pairs | 93.2 M | 86.5 % | 0.0 % | reverse; reverse, 2.1 % forward | 93.8 % (35.7 %) | 142 min after a restart for both | with care |
| ENCSR000AFF, skeletal muscle tissue, replicate 2 | total, pairs | 101.3 M | 83.4 % | 0.1 % | reverse; reverse, 1.7 % forward | 91.5 % (37.5 %) | 142 min after a restart for both | with care |
| ENCSR000AAK, dermis microvascular lymphatic vessel endothelial cell, replicate 1 | total, pairs | 226.4 M | 79.1 % | 0.0 % | reverse; reverse, 0.9 % forward | 93.6 % (41.7 %) | 263 min for both | use |
| ENCSR000AAK, dermis microvascular lymphatic vessel endothelial cell, replicate 2 | total, pairs | 220.4 M | 77.3 % | 0.1 % | reverse; reverse, 0.9 % forward | 94.4 % (40.7 %) | 263 min for both | use |
| ENCSR000AFG, skin of body, replicate 1 | total, pairs | 79.8 M | 85.1 % | 0.0 % | reverse; reverse, 1.5 % forward | 95.2 % (36.9 %) | 6 min after a restart for both | only rep1 |
| ENCSR000AFG, skin of body, replicate 2 | total, pairs | 113.7 M | 77.0 % | 0.1 % | reverse; reverse, 1.2 % forward | 96.0 % (39.5 %) | 6 min after a restart for both | only rep1 |
| ENCSR000AAL, nasal cavity respiratory epithelium epithelial cell of viscerocranial mucosa, replicate 1 | total, pairs | 212.2 M | 80.3 % | 0.0 % | reverse; reverse, 1.1 % forward | 96.6 % (39.3 %) | 85 min after a restart for both | use |
| ENCSR000AAL, nasal cavity respiratory epithelium epithelial cell of viscerocranial mucosa, replicate 2 | total, pairs | 181.3 M | 82.8 % | 0.0 % | reverse; reverse, 0.8 % forward | 93.8 % (38.1 %) | 85 min after a restart for both | use |
| ENCSR000AFJ, temporal lobe, replicate 1 | total, pairs | 30.9 M | 85.0 % | 0.0 % | reverse; reverse, 1.3 % forward | 89.5 % (31.4 %) | 64 min after a restart for both | use |
| ENCSR000AFJ, temporal lobe, replicate 2 | total, pairs | 142.0 M | 88.3 % | 0.0 % | reverse; reverse, 1.4 % forward | 95.4 % (31.7 %) | 64 min after a restart for both | use |
| ENCSR000AFL, tongue, replicate 1 | total, pairs | 67.5 M | 67.3 % | 0.0 % | reverse; reverse, 1.2 % forward | 87.2 % (39.3 %) | 22 min after a restart for both | with care |
| ENCSR000AFL, tongue, replicate 2 | total, pairs | 76.2 M | 74.6 % | 0.0 % | reverse; reverse, 1.0 % forward | 93.2 % (39.1 %) | 22 min after a restart for both | with care |
| ENCSR000AAT, epithelial cell of umbilical artery, replicate 1 | total, pairs | 200.7 M | 74.4 % | 0.1 % | reverse; reverse, 1.2 % forward | 93.7 % (42.3 %) | 150 min after a restart for both | do not use |
| ENCSR000AAT, epithelial cell of umbilical artery, replicate 2 | total, pairs | 88.2 M | 67.1 % | 0.1 % | reverse; reverse, 1.3 % forward | 94.2 % (41.5 %) | 150 min after a restart for both | do not use |
| ENCSR000AFK, thyroid gland, replicate 1 | total, pairs | 77.4 M | 87.5 % | 0.0 % | reverse; reverse, 1.0 % forward | 95.3 % (40.4 %) | 147 min for both | do not use |
| ENCSR000AFK, thyroid gland, replicate 2 | total, pairs | 87.9 M | 89.2 % | 0.0 % | reverse; reverse, 1.8 % forward | 94.4 % (38.2 %) | 147 min for both | do not use |
| ENCSR000AFN, uterus, replicate 1 | total, pairs | 71.0 M | 88.7 % | 0.0 % | reverse; reverse, 1.4 % forward | 95.5 % (37.6 %) | 126 min for both | use |
| ENCSR000AFN, uterus, replicate 2 | total, pairs | 87.6 M | 88.1 % | 0.0 % | reverse; reverse, 1.3 % forward | 95.6 % (36.3 %) | 126 min for both | use |
| ENCSR000AFO, camera-type eye, replicate 1 | total, pairs | 74.5 M | 85.1 % | 0.0 % | reverse; reverse, 1.3 % forward | 96.1 % (34.9 %) | 81 min for both | use |
| ENCSR000AFO, camera-type eye, replicate 2 | total, pairs | 71.8 M | 80.7 % | 0.0 % | reverse; reverse, 1.4 % forward | 93.5 % (33.6 %) | 81 min for both | use |
| ENCSR077EAM, CD4-positive, CD25-positive, alpha-beta regulatory T cell | total, single reads | 43.7 M | 86.9 % | 0.3 % | reverse; reverse, 2.6 % forward | 96.4 % (32.8 %) | 11 min after a restart | use |
| ENCSR000AAH, regular cardiac myocyte, replicate 1 | total, pairs | 203.8 M | 77.3 % | 0.0 % | reverse; reverse, 1.2 % forward | 93.9 % (38.2 %) | 156 min after a restart for both | do not use |
| ENCSR000AAH, regular cardiac myocyte, replicate 2 | total, pairs | 195.0 M | 75.1 % | 0.0 % | reverse; reverse, 1.0 % forward | 95.1 % (43.6 %) | 156 min after a restart for both | do not use |
| ENCSR000AAN, smooth muscle cell of the pulmonary artery, replicate 1 | total, pairs | 154.9 M | 76.3 % | 0.3 % | reverse; reverse, 1.2 % forward | 96.7 % (40.9 %) | 79 min after a restart for both | use |
| ENCSR000AAN, smooth muscle cell of the pulmonary artery, replicate 2 | total, pairs | 203.3 M | 81.0 % | 0.1 % | reverse; reverse, 1.1 % forward | 96.4 % (39.0 %) | 79 min after a restart for both | use |
| ENCSR000AAQ, renal cortical epithelial cell, replicate 1 | total, pairs | 202.8 M | 81.0 % | 0.0 % | reverse; reverse, 1.4 % forward | 96.5 % (38.8 %) | 70 min after a restart for both | with care |
| ENCSR000AAQ, renal cortical epithelial cell, replicate 2 | total, pairs | 186.1 M | 66.1 % | 0.1 % | reverse; reverse, 0.8 % forward | 93.7 % (39.9 %) | 70 min after a restart for both | with care |
| ENCSR000CTZ, mesenchymal stem cell of adipose, replicate 1 | total, pairs | 117.3 M | 90.3 % | 12.4 % | reverse; reverse, 1.4 % forward | 95.6 % (43.5 %) | 152 min for both | with care |
| ENCSR000CTZ, mesenchymal stem cell of adipose, replicate 2 | total, pairs | 157.6 M | 89.6 % | 8.9 % | reverse; reverse, 1.3 % forward | 96.1 % (38.0 %) | 152 min for both | with care |
| ENCSR000CUB, hair follicle dermal papilla cell, replicate 1 | total, pairs | 118.6 M | 85.6 % | 6.6 % | reverse; reverse, 1.4 % forward | 95.6 % (39.1 %) | 166 min for both | use |
| ENCSR000CUB, hair follicle dermal papilla cell, replicate 2 | total, pairs | 163.9 M | 87.2 % | 6.2 % | reverse; reverse, 1.5 % forward | 95.7 % (38.0 %) | 166 min for both | use |
| ENCSR816IZA, upper lobe of right lung | total, single reads | 35.1 M | 82.3 % | 0.1 % | reverse; reverse, 2.4 % forward | 96.7 % (44.0 %) | 21 min | use |
| ENCSR000AAJ, dermis lymphatic vessel endothelial cell, replicate 1 | total, pairs | 200.0 M | 81.9 % | 0.0 % | reverse; reverse, 1.1 % forward | 95.2 % (38.1 %) | 276 min after a restart for both | use |
| ENCSR000AAJ, dermis lymphatic vessel endothelial cell, replicate 2 | total, pairs | 220.9 M | 75.0 % | 0.1 % | reverse; reverse, 1.1 % forward | 94.7 % (37.3 %) | 276 min after a restart for both | use |
| ENCSR000AAU, smooth muscle cell of the umbilical artery, replicate 1 | total, pairs | 129.4 M | 67.2 % | 0.2 % | reverse; reverse, 1.1 % forward | 94.8 % (39.3 %) | 88 min after a restart for both | use |
| ENCSR000AAU, smooth muscle cell of the umbilical artery, replicate 2 | total, pairs | 175.4 M | 74.6 % | 0.1 % | reverse; reverse, 1.2 % forward | 96.5 % (40.1 %) | 88 min after a restart for both | use |
| ENCSR000CPY, K562 (chromatin fraction), replicate 3 | total, pairs | 133.5 M | 78.9 % | 0.4 % | reverse; reverse, 1.9 % forward | 93.8 % (27.1 %) | 86 min after a restart for both | with care |
| ENCSR000CPY, K562 (chromatin fraction), replicate 4 | total, pairs | 128.3 M | 70.7 % | 0.3 % | reverse; reverse, 2.1 % forward | 93.9 % (30.2 %) | 86 min after a restart for both | with care |
| ENCSR020YQE, mammary epithelial cell, replicate 1 | total, single reads | 42.5 M | 79.8 % | 0.1 % | reverse; reverse, 2.2 % forward | 96.8 % (50.7 %) | 52 min for both | use |
| ENCSR020YQE, mammary epithelial cell, replicate 2 | total, single reads | 39.8 M | 76.0 % | 0.2 % | reverse; reverse, 2.3 % forward | 96.3 % (47.0 %) | 52 min for both | use |
| ENCSR000AAP, lung microvascular endothelial cell, replicate 1 | total, pairs | 208.7 M | 73.7 % | 0.1 % | reverse; reverse, 1.1 % forward | 92.9 % (38.5 %) | 36 min after a restart for both | use |
| ENCSR000AAP, lung microvascular endothelial cell, replicate 2 | total, pairs | 198.1 M | 77.0 % | 0.0 % | reverse; reverse, 0.9 % forward | 92.7 % (41.3 %) | 36 min after a restart for both | use |
| ENCSR029KNZ, testis | total, pairs | 91.5 M | 90.3 % | 7.5 % | reverse; reverse, 3.0 % forward | 95.9 % (38.4 %) | 24 min after a restart | use |
| ENCSR000AAR, tracheal epithelial cell, replicate 1 | total, pairs | 189.7 M | 61.9 % | 0.1 % | reverse; reverse, 1.5 % forward | 93.1 % (42.0 %) | 351 min for both | use |
| ENCSR000AAR, tracheal epithelial cell, replicate 2 | total, pairs | 211.6 M | 56.5 % | 0.1 % | reverse; reverse, 1.1 % forward | 93.9 % (40.2 %) | 351 min for both | use |
| ENCSR000CUG, vein endothelial cell, replicate 1 | total, pairs | 132.8 M | 87.6 % | 11.6 % | reverse; reverse, 1.5 % forward | 96.1 % (42.7 %) | 19 min after a restart for both | use |
| ENCSR000CUG, vein endothelial cell, replicate 2 | total, pairs | 122.6 M | 90.1 % | 12.7 % | reverse; reverse, 1.4 % forward | 95.1 % (43.4 %) | 19 min after a restart for both | use |
| ENCSR052FJA, smooth muscle cell, replicate 1 | total, pairs | 104.5 M | 87.5 % | 9.8 % | reverse; reverse, 2.0 % forward | 94.5 % (43.1 %) | 97 min for both | use |
| ENCSR052FJA, smooth muscle cell, replicate 2 | total, pairs | 98.8 M | 87.9 % | 8.2 % | reverse; reverse, 2.1 % forward | 95.0 % (40.9 %) | 97 min for both | use |
| ENCSR073XFZ, OCI-LY7, replicate 1 | total, single reads | 45.0 M | 82.2 % | 0.1 % | reverse; reverse, 3.2 % forward | 96.5 % (43.1 %) | 39 min for both | use |
| ENCSR073XFZ, OCI-LY7, replicate 2 | total, single reads | 39.5 M | 83.9 % | 0.1 % | reverse; reverse, 3.1 % forward | 96.6 % (42.0 %) | 39 min for both | use |
| ENCSR111PSY, activated T-cell | total, single reads | 54.9 M | 68.6 % | 0.2 % | reverse; reverse, 2.5 % forward | 96.4 % (43.6 %) | 28 min | use |
| ENCSR000AEU, liver, replicate 1 | total, pairs | 171.4 M | 85.6 % | 0.0 % | reverse; reverse, 1.9 % forward | 96.2 % (34.8 %) | 269 min for both | use |
| ENCSR000AEU, liver, replicate 2 | total, pairs | 166.4 M | 87.0 % | 0.0 % | reverse; reverse, 1.2 % forward | 95.8 % (33.9 %) | 269 min for both | use |
| ENCSR000CUT, mononuclear cell | total, pairs | 209.0 M | 76.9 % | 13.8 % | reverse; reverse, 3.5 % forward | 94.3 % (29.3 %) | 129 min | use |
| ENCSR132VGJ, Right ventricle myocardium superior | total, single reads | 48.8 M | 83.0 % | 0.2 % | reverse; reverse, 1.9 % forward | 96.8 % (40.1 %) | 38 min | use |
| ENCSR149AHS, posterior vena cava | total, single reads | 61.1 M | 76.1 % | 0.1 % | reverse; reverse, 2.3 % forward | 96.9 % (42.3 %) | 27 min | use |
| ENCSR152FDX, activated naive CD4-positive, alpha-beta T cell | total, single reads | 50.7 M | 77.6 % | 0.1 % | reverse; reverse, 3.2 % forward | 96.5 % (44.6 %) | 26 min | use |
| ENCSR000CUA, hematopoietic multipotent progenitor cell | total, pairs | 236.3 M | 77.7 % | 8.8 % | reverse; reverse, 3.1 % forward | 93.7 % (39.4 %) | 125 min after a restart | use |
| ENCSR110BDY, cardiac atrium fibroblast, replicate 1 | total, pairs | 82.3 M | 87.0 % | 6.5 % | reverse; reverse, 0.8 % forward | 94.7 % (45.5 %) | 112 min for both | with care |
| ENCSR110BDY, cardiac atrium fibroblast, replicate 2 | total, pairs | 90.0 M | 82.6 % | 5.7 % | reverse; reverse, 0.8 % forward | 93.8 % (44.0 %) | 112 min for both | with care |
| ENCSR226KML, right lobe of liver | total, pairs | 41.2 M | 91.6 % | 20.9 % | reverse; reverse, 0.9 % forward | 95.6 % (36.7 %) | 14 min after a restart | use |
| ENCSR244HHV, placenta | total, single reads | 62.1 M | 85.6 % | 0.0 % | reverse; reverse, 2.6 % forward | 96.9 % (38.8 %) | 26 min | use |
| ENCSR272UNO, tibial nerve | total, pairs | 62.9 M | 89.1 % | 13.6 % | reverse; reverse, 1.5 % forward | 93.8 % (41.6 %) | 42 min | use |
| ENCSR282GZU, activated CD8-positive, alpha-beta T cell | total, single reads | 52.0 M | 73.9 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.3 % (45.4 %) | 47 min | use |
| ENCSR450ENK, suprapubic skin | total, pairs | 51.5 M | 86.1 % | 23.7 % | reverse; reverse, 2.4 % forward | 93.9 % (37.5 %) | 40 min | use |
| ENCSR000AAS, smooth muscle cell of trachea, replicate 1 | total, pairs | 173.9 M | 66.1 % | 0.1 % | reverse; reverse, 1.3 % forward | 94.1 % (41.3 %) | 366 min for both | use |
| ENCSR000AAS, smooth muscle cell of trachea, replicate 2 | total, pairs | 205.3 M | 73.3 % | 0.1 % | reverse; reverse, 1.3 % forward | 95.4 % (42.9 %) | 366 min for both | use |
| ENCSR000CTX, placental pericyte, replicate 1 | total, pairs | 129.1 M | 83.3 % | 19.1 % | reverse; reverse, 1.2 % forward | 94.7 % (42.0 %) | 335 min for both | with care |
| ENCSR000CTX, placental pericyte, replicate 2 | total, pairs | 167.5 M | 88.4 % | 6.9 % | reverse; reverse, 1.5 % forward | 95.9 % (42.1 %) | 335 min for both | with care |
| ENCSR000CUO, mesenchymal stem cell of Wharton's jelly, replicate 1 | total, pairs | 126.5 M | 91.4 % | 14.8 % | reverse; reverse, 1.3 % forward | 94.9 % (45.3 %) | 51 min after a restart for both | use |
| ENCSR000CUO, mesenchymal stem cell of Wharton's jelly, replicate 2 | total, pairs | 111.0 M | 89.3 % | 15.7 % | reverse; reverse, 1.2 % forward | 94.8 % (46.3 %) | 51 min after a restart for both | use |
| ENCSR168PXI, mesothelial cell of epicardium, replicate 1 | total, single reads | 73.2 M | 82.6 % | 0.1 % | reverse; reverse, 3.1 % forward | 97.1 % (44.5 %) | 115 min for all | use |
| ENCSR168PXI, mesothelial cell of epicardium, replicate 2 | total, single reads | 78.7 M | 83.1 % | 0.1 % | reverse; reverse, 3.1 % forward | 97.2 % (44.4 %) | 115 min for all | use |
| ENCSR168PXI, mesothelial cell of epicardium, replicate 3 | total, single reads | 62.7 M | 82.6 % | 0.1 % | reverse; reverse, 3.0 % forward | 97.1 % (45.0 %) | 115 min for all | use |
| ENCSR198TKA, mesangial cell, replicate 1 | total, pairs | 62.3 M | 89.9 % | 4.7 % | reverse; reverse, 0.5 % forward | 94.5 % (53.9 %) | 93 min for both | with care |
| ENCSR198TKA, mesangial cell, replicate 2 | total, pairs | 114.8 M | 91.0 % | 6.1 % | reverse; reverse, 0.8 % forward | 94.4 % (49.1 %) | 93 min for both | with care |
| ENCSR297AZN, CD4-positive, alpha-beta memory T cell | total, single reads | 52.5 M | 76.5 % | 0.1 % | reverse; reverse, 4.0 % forward | 96.8 % (34.3 %) | 12 min after a restart | use |
| ENCSR321PGV, lower leg skin | total, pairs | 55.8 M | 89.5 % | 15.2 % | reverse; reverse, 1.2 % forward | 96.2 % (45.0 %) | 38 min | use |
| ENCSR000AAV, uterine smooth muscle cell, replicate 1 | total, pairs | 184.3 M | 72.2 % | 0.1 % | reverse; reverse, 1.1 % forward | 95.2 % (43.3 %) | 70 min after a restart for both | use |
| ENCSR000AAV, uterine smooth muscle cell, replicate 2 | total, pairs | 216.9 M | 69.1 % | 0.1 % | reverse; reverse, 1.4 % forward | 95.4 % (41.8 %) | 70 min after a restart for both | use |
| ENCSR000CUE, articular chondrocyte of knee joint, replicate 1 | total, pairs | 214.4 M | 85.7 % | 7.0 % | reverse; reverse, 1.4 % forward | 96.2 % (38.6 %) | 203 min for both | use |
| ENCSR000CUE, articular chondrocyte of knee joint, replicate 2 | total, pairs | 179.8 M | 87.1 % | 7.1 % | reverse; reverse, 1.6 % forward | 96.6 % (39.7 %) | 203 min for both | use |
| ENCSR118TVR, epithelial cell of proximal tubule, replicate 1 | total, pairs | 102.8 M | 80.9 % | 9.7 % | reverse; reverse, 1.0 % forward | 94.2 % (54.3 %) | 79 min after a restart for both | use |
| ENCSR118TVR, epithelial cell of proximal tubule, replicate 2 | total, pairs | 99.3 M | 74.2 % | 3.4 % | reverse; reverse, 0.8 % forward | 95.1 % (55.6 %) | 79 min after a restart for both | use |
| ENCSR244ISQ, neural progenitor cell, replicate 1 | total, pairs | 101.1 M | 87.7 % | 7.0 % | reverse; reverse, 1.7 % forward | 96.2 % (45.1 %) | 107 min for both | use |
| ENCSR244ISQ, neural progenitor cell, replicate 2 | total, pairs | 102.0 M | 89.6 % | 6.8 % | reverse; reverse, 1.5 % forward | 95.6 % (34.2 %) | 107 min for both | use |
| ENCSR336VTK, T-cell | total, single reads | 112.8 M | 71.8 % | 0.1 % | reverse; reverse, 4.5 % forward | 96.1 % (37.2 %) | 48 min | use |
| ENCSR343XXH, mucosa of gallbladder | total, single reads | 65.5 M | 82.6 % | 0.1 % | reverse; reverse, 2.1 % forward | 97.1 % (44.2 %) | 50 min | use |
| ENCSR495HDM, prostate gland | total, pairs | 38.6 M | 88.2 % | 15.3 % | reverse; reverse, 2.0 % forward | 94.2 % (40.7 %) | 32 min | do not use |
| ENCSR000CUD, mesenchymal stem cell of the bone marrow, replicate 1 | total, pairs | 174.0 M | 88.2 % | 9.8 % | reverse; reverse, 1.3 % forward | 95.4 % (44.0 %) | 278 min for both | use |
| ENCSR000CUD, mesenchymal stem cell of the bone marrow, replicate 2 | total, pairs | 189.7 M | 88.8 % | 13.5 % | reverse; reverse, 1.5 % forward | 95.8 % (39.2 %) | 278 min for both | use |
| ENCSR000CUF, osteoblast, replicate 1 | total, pairs | 207.3 M | 83.5 % | 7.5 % | reverse; reverse, 1.3 % forward | 94.8 % (39.8 %) | 253 min for both | use |
| ENCSR000CUF, osteoblast, replicate 2 | total, pairs | 195.8 M | 85.5 % | 8.3 % | reverse; reverse, 1.5 % forward | 95.5 % (39.3 %) | 253 min for both | use |
| ENCSR000CUH, fibroblast of dermis, replicate 1 | total, pairs | 184.9 M | 86.6 % | 9.1 % | reverse; reverse, 1.8 % forward | 95.6 % (38.8 %) | 210 min for both | use |
| ENCSR000CUH, fibroblast of dermis, replicate 2 | total, pairs | 182.4 M | 84.4 % | 8.3 % | reverse; reverse, 1.7 % forward | 95.4 % (40.5 %) | 210 min for both | use |
| ENCSR254JJM, Daoy, replicate 1 | total, pairs | 84.0 M | 78.3 % | 2.8 % | reverse; reverse, 0.9 % forward | 93.3 % (44.5 %) | 39 min after a restart for both | use |
| ENCSR254JJM, Daoy, replicate 2 | total, pairs | 113.0 M | 82.0 % | 2.9 % | reverse; reverse, 1.0 % forward | 94.4 % (47.4 %) | 39 min after a restart for both | use |
| ENCSR352JCY, type B pancreatic cell, replicate 1 | total, single reads | 42.5 M | 80.5 % | 0.1 % | reverse; reverse, 2.4 % forward | 97.0 % (50.2 %) | 38 min for both | with care |
| ENCSR352JCY, type B pancreatic cell, replicate 2 | total, single reads | 41.6 M | 78.8 % | 0.1 % | reverse; reverse, 2.3 % forward | 96.9 % (49.8 %) | 38 min for both | with care |
| ENCSR357BYU, left lobe of liver | total, single reads | 55.4 M | 77.1 % | 0.2 % | reverse; reverse, 2.6 % forward | 96.7 % (32.9 %) | 29 min | use |
| ENCSR825UXP, lower lobe of right lung | total, single reads | 38.0 M | 82.8 % | 0.1 % | reverse; reverse, 2.5 % forward | 97.1 % (43.9 %) | 27 min | use |
| ENCSR000CUQ, melanocyte of skin, replicate 1 | total, pairs | 145.7 M | 84.4 % | 10.7 % | reverse; reverse, 1.5 % forward | 94.3 % (45.1 %) | 192 min for both | use |
| ENCSR000CUQ, melanocyte of skin, replicate 2 | total, pairs | 141.3 M | 86.6 % | 17.3 % | reverse; reverse, 1.6 % forward | 95.4 % (43.5 %) | 192 min for both | use |
| ENCSR146LBD, vagina | total, pairs | 73.5 M | 35.6 % | 10.8 % | reverse; reverse, 1.2 % forward | 93.0 % (44.5 %) | 110 min after a restart | with care |
| ENCSR233IJT, astrocyte, replicate 1 | total, pairs | 99.7 M | 44.0 % | 2.3 % | reverse; reverse, 0.6 % forward | 91.5 % (42.2 %) | 71 min after a restart for both | with care |
| ENCSR233IJT, astrocyte, replicate 2 | total, pairs | 98.9 M | 26.0 % | 3.1 % | reverse; reverse, 0.8 % forward | 91.0 % (41.5 %) | 71 min after a restart for both | with care |
| ENCSR320BRR, RPMI7951, replicate 1 | total, pairs | 80.1 M | 81.2 % | 6.5 % | reverse; reverse, 1.1 % forward | 95.0 % (46.7 %) | 111 min for both | use |
| ENCSR320BRR, RPMI7951, replicate 2 | total, pairs | 84.8 M | 81.0 % | 9.0 % | reverse; reverse, 1.0 % forward | 95.3 % (45.6 %) | 111 min for both | use |
| ENCSR341VFG, activated T-helper 2 cell, replicate 1 | total, single reads | 64.6 M | 81.1 % | 0.1 % | reverse; reverse, 2.5 % forward | 96.7 % (47.7 %) | 63 min for both | use |
| ENCSR341VFG, activated T-helper 2 cell, replicate 2 | total, single reads | 66.6 M | 81.1 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.6 % (47.9 %) | 63 min for both | use |
| ENCSR398REC, activated B cell, replicate 1 | total, single reads | 67.8 M | 83.8 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.7 % (38.0 %) | 74 min for both | use |
| ENCSR398REC, activated B cell, replicate 2 | total, single reads | 67.8 M | 77.0 % | 1.5 % | reverse; reverse, 2.8 % forward | 96.7 % (39.9 %) | 74 min for both | use |
| ENCSR401DHH, activated CD4-positive, alpha-beta memory T cell | total, single reads | 54.3 M | 76.4 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.4 % (43.9 %) | 38 min | use |
| ENCSR413QAL, osteocyte, replicate 1 | total, single reads | 39.7 M | 84.2 % | 0.1 % | reverse; reverse, 2.1 % forward | 96.6 % (46.7 %) | 41 min for both | use |
| ENCSR413QAL, osteocyte, replicate 2 | total, single reads | 40.8 M | 84.2 % | 0.1 % | reverse; reverse, 2.0 % forward | 96.8 % (47.2 %) | 41 min for both | use |
| ENCSR332DBS, LHCN-M2, replicate 1 | total, pairs | 93.4 M | 74.3 % | 8.7 % | reverse; reverse, 0.9 % forward | 94.7 % (47.6 %) | 154 min for both | use |
| ENCSR332DBS, LHCN-M2, replicate 2 | total, pairs | 111.6 M | 80.0 % | 11.9 % | reverse; reverse, 1.1 % forward | 96.0 % (48.4 %) | 154 min for both | use |
| ENCSR369RVN, cardiac ventricle fibroblast, replicate 1 | total, pairs | 98.3 M | 90.6 % | 8.6 % | reverse; reverse, 0.8 % forward | 95.2 % (43.9 %) | 130 min for both | use |
| ENCSR369RVN, cardiac ventricle fibroblast, replicate 2 | total, pairs | 73.3 M | 90.3 % | 7.5 % | reverse; reverse, 0.8 % forward | 94.8 % (43.8 %) | 130 min for both | use |
| ENCSR371VGV, myometrial cell, replicate 1 | total, pairs | 81.9 M | 86.7 % | 4.4 % | reverse; reverse, 0.6 % forward | 94.4 % (48.0 %) | 130 min for both | use |
| ENCSR371VGV, myometrial cell, replicate 2 | total, pairs | 79.5 M | 86.1 % | 3.5 % | reverse; reverse, 0.7 % forward | 93.0 % (47.0 %) | 130 min for both | use |
| ENCSR373BDG, kidney epithelial cell, replicate 1 | total, pairs | 106.2 M | 86.3 % | 9.3 % | reverse; reverse, 0.8 % forward | 95.5 % (51.8 %) | 135 min for both | use |
| ENCSR373BDG, kidney epithelial cell, replicate 2 | total, pairs | 92.2 M | 86.3 % | 11.1 % | reverse; reverse, 0.9 % forward | 95.4 % (52.0 %) | 135 min for both | use |
| ENCSR411MUF, CD4-positive, alpha-beta T cell | total, single reads | 63.5 M | 76.9 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.4 % (31.6 %) | 47 min | use |
| ENCSR429EWK, thoracic aorta | total, pairs | 89.4 M | 89.9 % | 7.8 % | reverse; reverse, 2.1 % forward | 91.0 % (37.9 %) | 66 min | use |
| ENCSR438YPF, breast epithelium | total, pairs | 75.9 M | 92.4 % | 14.6 % | reverse; reverse, 1.8 % forward | 95.6 % (41.0 %) | 62 min | use |
| ENCSR474TRG, esophagus squamous epithelium | total, pairs | 60.3 M | 89.0 % | 14.3 % | reverse; reverse, 1.3 % forward | 95.6 % (43.7 %) | 36 min | use |
| ENCSR501DTN, CD8-positive, alpha-beta T cell | total, single reads | 52.8 M | 72.6 % | 0.2 % | reverse; reverse, 2.9 % forward | 96.3 % (31.0 %) | 28 min | use |
| ENCSR692DIM, naive thymus-derived CD8-positive, alpha-beta T cell | total, single reads | 47.0 M | 76.0 % | 0.1 % | reverse; reverse, 4.5 % forward | 96.5 % (34.8 %) | 25 min | use |
| ENCSR000CUI, skeletal muscle satellite cell, replicate 1 | total, pairs | 220.5 M | 77.0 % | 10.1 % | reverse; reverse, 1.5 % forward | 94.5 % (45.0 %) | 330 min for both | only rep2 |
| ENCSR000CUI, skeletal muscle satellite cell, replicate 2 | total, pairs | 204.5 M | 79.0 % | 11.6 % | reverse; reverse, 1.4 % forward | 94.6 % (46.2 %) | 330 min for both | only rep2 |
| ENCSR000CUJ, fibroblast of the aortic adventitia, replicate 1 | total, pairs | 216.2 M | 49.5 % | 5.9 % | reverse; reverse, 1.9 % forward | 89.9 % (35.8 %) | 326 min for both | with care |
| ENCSR000CUJ, fibroblast of the aortic adventitia, replicate 2 | total, pairs | 190.9 M | 86.3 % | 12.1 % | reverse; reverse, 1.5 % forward | 96.6 % (42.4 %) | 326 min for both | with care |
| ENCSR362HMX, pericardium fibroblast, replicate 1 | total, pairs | 123.0 M | 83.9 % | 10.2 % | reverse; reverse, 0.6 % forward | 93.9 % (44.8 %) | 205 min for both | use |
| ENCSR362HMX, pericardium fibroblast, replicate 2 | total, pairs | 119.0 M | 84.1 % | 7.8 % | reverse; reverse, 0.6 % forward | 94.3 % (46.2 %) | 205 min for both | use |
| ENCSR469WPG, Caco-2, replicate 1 | total, single reads | 42.3 M | 80.5 % | 0.1 % | reverse; reverse, 2.4 % forward | 96.9 % (49.8 %) | 35 min for both | use |
| ENCSR469WPG, Caco-2, replicate 2 | total, single reads | 41.3 M | 80.4 % | 0.1 % | reverse; reverse, 2.3 % forward | 96.8 % (50.1 %) | 35 min for both | use |
| ENCSR475KPG, activated T-helper 1 cell, replicate 1 | total, single reads | 64.4 M | 81.1 % | 0.1 % | reverse; reverse, 2.7 % forward | 96.6 % (45.1 %) | 47 min for both | use |
| ENCSR475KPG, activated T-helper 1 cell, replicate 2 | total, single reads | 58.6 M | 81.6 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.8 % (44.9 %) | 47 min for both | use |
| ENCSR504NIU, subcutaneous adipose tissue | total, pairs | 54.7 M | 91.1 % | 27.8 % | reverse; reverse, 1.4 % forward | 95.7 % (39.2 %) | 46 min | use |
| ENCSR516BJM, colonic mucosa | total, single reads | 49.8 M | 75.1 % | 0.2 % | reverse; reverse, 1.9 % forward | 96.7 % (50.8 %) | 37 min | use |
| ENCSR516TTH, left ventricle myocardium inferior | total, single reads | 48.5 M | 84.0 % | 0.2 % | reverse; reverse, 1.9 % forward | 96.9 % (40.3 %) | 32 min | use |
| ENCSR000CUK, thoracic aorta endothelial cell, replicate 1 | total, pairs | 176.0 M | 87.4 % | 8.8 % | reverse; reverse, 1.2 % forward | 96.8 % (41.2 %) | 243 min for both | use |
| ENCSR000CUK, thoracic aorta endothelial cell, replicate 2 | total, pairs | 177.8 M | 86.1 % | 8.6 % | reverse; reverse, 1.2 % forward | 96.4 % (40.4 %) | 243 min for both | use |
| ENCSR000CUL, fibroblast of villous mesenchyme, replicate 1 | total, pairs | 209.0 M | 85.7 % | 5.6 % | reverse; reverse, 1.5 % forward | 95.0 % (40.8 %) | 276 min for both | use |
| ENCSR000CUL, fibroblast of villous mesenchyme, replicate 2 | total, pairs | 206.4 M | 83.7 % | 4.8 % | reverse; reverse, 1.7 % forward | 94.5 % (44.1 %) | 276 min for both | use |
| ENCSR000CUM, subcutaneous preadipocyte, replicate 1 | total, pairs | 139.3 M | 88.1 % | 7.1 % | reverse; reverse, 1.5 % forward | 95.5 % (44.0 %) | 182 min for both | use |
| ENCSR000CUM, subcutaneous preadipocyte, replicate 2 | total, pairs | 165.8 M | 83.8 % | 11.3 % | reverse; reverse, 1.3 % forward | 94.2 % (46.1 %) | 182 min for both | use |
| ENCSR000CUP, placental epithelial cell, replicate 1 | total, pairs | 144.8 M | 88.2 % | 7.1 % | reverse; reverse, 1.6 % forward | 95.1 % (40.5 %) | 190 min for both | use |
| ENCSR000CUP, placental epithelial cell, replicate 2 | total, pairs | 170.0 M | 83.7 % | 6.1 % | reverse; reverse, 2.3 % forward | 93.7 % (40.1 %) | 190 min for both | use |
| ENCSR379YAE, cardiac muscle cell, replicate 1 | total, pairs | 107.1 M | 88.4 % | 10.5 % | reverse; reverse, 2.4 % forward | 94.6 % (45.7 %) | 137 min for both | use |
| ENCSR379YAE, cardiac muscle cell, replicate 2 | total, pairs | 94.9 M | 88.8 % | 13.0 % | reverse; reverse, 1.6 % forward | 94.6 % (47.6 %) | 137 min for both | use |
| ENCSR444WHQ, skeletal muscle myoblast, replicate 1 | total, pairs | 108.9 M | 82.0 % | 11.3 % | reverse; reverse, 1.9 % forward | 95.7 % (43.3 %) | 113 min for both | use |
| ENCSR444WHQ, skeletal muscle myoblast, replicate 2 | total, pairs | 84.9 M | 82.0 % | 14.2 % | reverse; reverse, 1.9 % forward | 95.5 % (43.9 %) | 113 min for both | use |
| ENCSR450EXF, WTC11, replicate 1 | total, single reads | 63.1 M | 71.9 % | 0.2 % | reverse; reverse, 2.9 % forward | 96.6 % (53.2 %) | 97 min for all | use |
| ENCSR450EXF, WTC11, replicate 2 | total, single reads | 67.8 M | 71.2 % | 0.2 % | reverse; reverse, 2.9 % forward | 96.7 % (53.4 %) | 97 min for all | use |
| ENCSR450EXF, WTC11, replicate 3 | total, single reads | 78.7 M | 71.4 % | 0.2 % | reverse; reverse, 3.0 % forward | 96.8 % (51.8 %) | 97 min for all | use |
| ENCSR490SQH, H7, replicate 1 | total, pairs | 99.0 M | 83.8 % | 11.8 % | reverse; reverse, 2.2 % forward | 96.4 % (50.2 %) | 113 min for both | use |
| ENCSR490SQH, H7, replicate 2 | total, pairs | 109.5 M | 82.7 % | 4.9 % | reverse; reverse, 2.1 % forward | 96.4 % (51.5 %) | 113 min for both | use |
| ENCSR504VXC, A375, replicate 1 | total, pairs | 115.4 M | 76.9 % | 4.8 % | reverse; reverse, 2.1 % forward | 94.9 % (53.0 %) | 39 min after a restart for both | use |
| ENCSR504VXC, A375, replicate 2 | total, pairs | 107.3 M | 65.3 % | 5.4 % | reverse; reverse, 1.9 % forward | 94.4 % (53.2 %) | 39 min after a restart for both | use |
| ENCSR528ZKN, gastroesophageal sphincter | total, pairs | 52.6 M | 89.8 % | 10.5 % | reverse; reverse, 1.7 % forward | 95.2 % (41.9 %) | 7 min after a restart | use |
| ENCSR538FRP, activated CD8-positive, alpha-beta memory T cell | total, single reads | 52.9 M | 77.0 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.5 % (44.9 %) | 34 min | use |
| ENCSR544SAU, Peyer's patch | total, pairs | 49.1 M | 90.5 % | 37.6 % | reverse; reverse, 1.9 % forward | 94.3 % (37.4 %) | 41 min | with care |
| ENCSR558SEE, A673, replicate 1 | total, single reads | 43.7 M | 81.3 % | 0.1 % | reverse; reverse, 2.5 % forward | 96.6 % (47.6 %) | 40 min for both | use |
| ENCSR558SEE, A673, replicate 2 | total, single reads | 41.2 M | 81.0 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.6 % (49.0 %) | 40 min for both | use |
| ENCSR559HWG, endodermal cell, replicate 1 | total, single reads | 35.2 M | 82.1 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.7 % (46.8 %) | 63 min for all | use |
| ENCSR559HWG, endodermal cell, replicate 2 | total, single reads | 39.2 M | 80.9 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.8 % (47.4 %) | 63 min for all | use |
| ENCSR559HWG, endodermal cell, replicate 3 | total, single reads | 39.9 M | 75.8 % | 0.1 % | reverse; reverse, 2.7 % forward | 96.6 % (47.0 %) | 63 min for all | use |
| ENCSR568YRP, SJCRH30, replicate 1 | total, pairs | 92.6 M | 85.0 % | 8.7 % | reverse; reverse, 1.9 % forward | 97.2 % (44.1 %) | 120 min for both | use |
| ENCSR568YRP, SJCRH30, replicate 2 | total, pairs | 127.1 M | 88.0 % | 8.4 % | reverse; reverse, 2.2 % forward | 97.3 % (42.8 %) | 120 min for both | use |
| ENCSR571RXE, right atrium auricular region | total, pairs | 55.9 M | 94.1 % | 47.1 % | reverse; reverse, 1.2 % forward | 95.4 % (42.0 %) | 41 min | with care |
| ENCSR580GSX, A172, replicate 1 | total, pairs | 105.3 M | 84.0 % | 3.4 % | reverse; reverse, 0.9 % forward | 95.1 % (45.1 %) | 122 min for both | use |
| ENCSR580GSX, A172, replicate 2 | total, pairs | 89.5 M | 84.0 % | 4.9 % | reverse; reverse, 1.0 % forward | 95.8 % (47.2 %) | 122 min for both | use |
| ENCSR586SYA, body of pancreas | total, pairs | 48.5 M | 85.8 % | 10.9 % | reverse; reverse, 1.9 % forward | 93.1 % (41.0 %) | 37 min | use |
| ENCSR588TIV, T-helper 2 cell, replicate 1 | total, single reads | 64.9 M | 83.6 % | 0.1 % | reverse; reverse, 2.8 % forward | 96.8 % (45.2 %) | 50 min for both | use |
| ENCSR588TIV, T-helper 2 cell, replicate 2 | total, single reads | 73.7 M | 83.3 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.9 % (45.2 %) | 50 min for both | use |
| ENCSR596KAH, dorsolateral prefrontal cortex | total, single reads | 51.5 M | 89.9 % | 0.1 % | reverse; reverse, 2.5 % forward | 96.5 % (34.9 %) | 25 min | use |
| ENCSR620LQN, esophagus muscularis mucosa | total, pairs | 52.8 M | 91.3 % | 11.6 % | reverse; reverse, 1.6 % forward | 96.2 % (43.7 %) | 38 min | use |
| ENCSR620NSN, bronchus fibroblast of lung, replicate 1 | total, pairs | 71.5 M | 88.6 % | 4.3 % | reverse; reverse, 0.5 % forward | 94.3 % (52.7 %) | 105 min for both | use |
| ENCSR620NSN, bronchus fibroblast of lung, replicate 2 | total, pairs | 110.0 M | 88.9 % | 4.2 % | reverse; reverse, 0.5 % forward | 94.8 % (51.6 %) | 105 min for both | use |
| ENCSR631NUQ, sciatic nerve | total, single reads | 53.1 M | 78.6 % | 0.1 % | reverse; reverse, 2.3 % forward | 96.8 % (40.2 %) | 29 min | use |
| ENCSR636QDK, esophagus mucosa | total, single reads | 56.1 M | 71.9 % | 0.2 % | reverse; reverse, 2.0 % forward | 96.2 % (46.0 %) | 28 min | use |
| ENCSR652PHZ, left cardiac atrium | total, single reads | 48.1 M | 82.9 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.9 % (45.7 %) | 24 min | use |
| ENCSR674KHG, mucosa of descending colon | total, single reads | 52.5 M | 81.1 % | 0.1 % | reverse; reverse, 2.4 % forward | 96.9 % (42.9 %) | 31 min | use |
| ENCSR000CVT, GM12878 (nucleolus fraction), replicate 3 | total, pairs | 206.4 M | 83.2 % | 0.9 % | reverse; reverse, 2.7 % forward | 93.6 % (25.7 %) | 191 min for both | use |
| ENCSR000CVT, GM12878 (nucleolus fraction), replicate 4 | total, pairs | 170.2 M | 78.2 % | 1.2 % | reverse; reverse, 2.8 % forward | 93.4 % (25.5 %) | 191 min for both | use |
| ENCSR712BRU, H9, replicate 1 | total, single reads | 53.8 M | 74.7 % | 0.1 % | reverse; reverse, 2.6 % forward | 96.7 % (51.0 %) | 50 min for both | use |
| ENCSR712BRU, H9, replicate 2 | total, single reads | 54.3 M | 75.8 % | 0.1 % | reverse; reverse, 2.7 % forward | 97.0 % (50.7 %) | 50 min for both | use |
| ENCSR718RTN, lower lobe of left lung | total, single reads | 46.5 M | 82.0 % | 0.1 % | reverse; reverse, 2.5 % forward | 96.9 % (47.6 %) | 26 min | use |
| ENCSR719PXC, ascending aorta | total, pairs | 51.3 M | 76.5 % | 19.4 % | reverse; reverse, 5.0 % forward | 85.9 % (33.4 %) | 50 min | with care |
| ENCSR729CAZ, omental fat pad | total, pairs | 53.0 M | 92.4 % | 22.7 % | reverse; reverse, 1.6 % forward | 95.9 % (42.5 %) | 49 min | use |
| ENCSR733JBX, progenitor cell of endocrine pancreas, replicate 1 | total, single reads | 50.8 M | 83.6 % | 0.1 % | reverse; reverse, 2.6 % forward | 97.1 % (43.8 %) | 45 min for both | use |
| ENCSR733JBX, progenitor cell of endocrine pancreas, replicate 2 | total, single reads | 49.6 M | 83.9 % | 0.1 % | reverse; reverse, 2.6 % forward | 97.2 % (44.4 %) | 45 min for both | use |
| ENCSR743GKS, PC-9, replicate 1 | total, single reads | 38.3 M | 80.4 % | 0.1 % | reverse; reverse, 3.4 % forward | 96.8 % (51.2 %) | 36 min for both | use |
| ENCSR743GKS, PC-9, replicate 2 | total, single reads | 37.0 M | 71.0 % | 0.1 % | reverse; reverse, 3.2 % forward | 96.3 % (51.7 %) | 36 min for both | use |
| ENCSR743TJZ, T-helper 1 cell, replicate 1 | total, single reads | 62.0 M | 84.3 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.7 % (43.1 %) | 46 min for both | use |
| ENCSR743TJZ, T-helper 1 cell, replicate 2 | total, single reads | 61.9 M | 84.0 % | 0.1 % | reverse; reverse, 3.0 % forward | 96.7 % (43.2 %) | 46 min for both | use |
| ENCSR759TPN, left colon | total, single reads | 52.3 M | 77.0 % | 0.1 % | reverse; reverse, 2.1 % forward | 96.7 % (43.2 %) | 30 min | use |
| ENCSR816HLU, left lung | total, single reads | 50.6 M | 81.0 % | 0.1 % | reverse; reverse, 2.3 % forward | 97.0 % (47.6 %) | 29 min | use |
| ENCSR653DFZ, G401, replicate 1 | total, pairs | 91.2 M | 50.8 % | 2.7 % | reverse; reverse, 1.0 % forward | 93.0 % (45.8 %) | 194 min for both | use |
| ENCSR653DFZ, G401, replicate 2 | total, pairs | 108.4 M | 61.4 % | 3.9 % | reverse; reverse, 1.0 % forward | 94.4 % (45.4 %) | 194 min for both | use |
| ENCSR680USE, hair follicular keratinocyte, replicate 1 | total, pairs | 86.1 M | 89.6 % | 8.3 % | reverse; reverse, 0.5 % forward | 94.9 % (46.9 %) | 121 min for both | use |
| ENCSR680USE, hair follicular keratinocyte, replicate 2 | total, pairs | 87.2 M | 88.6 % | 5.9 % | reverse; reverse, 0.5 % forward | 95.0 % (50.3 %) | 121 min for both | use |
| ENCSR696SMK, M059J, replicate 1 | total, pairs | 86.6 M | 73.4 % | 10.9 % | reverse; reverse, 0.6 % forward | 93.6 % (45.6 %) | 125 min for both | use |
| ENCSR696SMK, M059J, replicate 2 | total, pairs | 115.6 M | 76.9 % | 10.4 % | reverse; reverse, 0.7 % forward | 96.0 % (49.1 %) | 125 min for both | use |
| ENCSR699YJR, muscle of leg | total, pairs | 228.8 M | 66.5 % | 5.7 % | reverse; reverse, 1.5 % forward | 97.9 % (43.1 %) | 143 min | use |
| ENCSR761SHI, neural crest cell, replicate 1 | total, single reads | 39.8 M | 82.1 % | 0.1 % | reverse; reverse, 2.7 % forward | 96.9 % (47.9 %) | 41 min for both | use |
| ENCSR761SHI, neural crest cell, replicate 2 | total, single reads | 50.1 M | 81.3 % | 0.1 % | reverse; reverse, 2.8 % forward | 96.8 % (47.9 %) | 41 min for both | use |
| ENCSR774MGO, chondrocyte, replicate 1 | total, single reads | 36.6 M | 83.7 % | 0.1 % | reverse; reverse, 2.3 % forward | 96.7 % (46.6 %) | 77 min for all | with care |
| ENCSR774MGO, chondrocyte, replicate 2 | total, single reads | 61.3 M | 82.1 % | 0.1 % | reverse; reverse, 1.9 % forward | 97.0 % (46.4 %) | 77 min for all | with care |
| ENCSR774MGO, chondrocyte, replicate 3 | total, single reads | 37.5 M | 81.7 % | 0.1 % | reverse; reverse, 1.7 % forward | 96.8 % (46.6 %) | 77 min for all | with care |
| ENCSR800WIY, transverse colon | total, pairs | 78.5 M | 91.5 % | 41.4 % | reverse; reverse, 1.7 % forward | 95.0 % (40.4 %) | 61 min | with care |
| ENCSR815NTL, MCF 10A, replicate 1 | total, single reads | 39.4 M | 75.8 % | 0.2 % | reverse; reverse, 2.4 % forward | 96.5 % (47.3 %) | 36 min for both | use |
| ENCSR815NTL, MCF 10A, replicate 2 | total, single reads | 39.9 M | 75.7 % | 0.3 % | reverse; reverse, 2.2 % forward | 96.5 % (48.1 %) | 36 min for both | use |
| ENCSR818DBU, cardiac septum | total, single reads | 52.9 M | 85.9 % | 0.1 % | reverse; reverse, 2.1 % forward | 97.1 % (41.8 %) | 30 min | use |
| ENCSR831GLL, T-helper 17 cell | total, single reads | 58.4 M | 84.9 % | 0.1 % | reverse; reverse, 2.7 % forward | 96.5 % (34.5 %) | 23 min | use |
| ENCSR838XNO, mesenteric fat pad | total, single reads | 45.4 M | 80.6 % | 0.1 % | reverse; reverse, 1.9 % forward | 96.7 % (44.4 %) | 22 min | use |
| ENCSR897JEH, Calu3, replicate 1 | total, single reads | 41.7 M | 81.2 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.9 % (48.2 %) | 45 min for both | use |
| ENCSR897JEH, Calu3, replicate 2 | total, single reads | 39.3 M | 80.1 % | 0.1 % | reverse; reverse, 2.9 % forward | 96.9 % (48.1 %) | 45 min for both | use |
| ENCSR584JXD, Caki2, replicate 1 | total, pairs | 90.5 M | 41.4 % | 2.2 % | reverse; reverse, 0.7 % forward | 92.5 % (43.2 %) | 109 min after a restart for both | with care |
| ENCSR584JXD, Caki2, replicate 2 | total, pairs | 129.4 M | 41.9 % | 2.4 % | reverse; reverse, 0.8 % forward | 93.2 % (45.5 %) | 109 min after a restart for both | with care |
| ENCSR797BPP, GM23248, replicate 1 | total, pairs | 91.4 M | 78.2 % | 3.4 % | reverse; reverse, 0.7 % forward | 93.7 % (41.7 %) | 146 min for both | use |
| ENCSR797BPP, GM23248, replicate 2 | total, pairs | 98.5 M | 76.5 % | 4.0 % | reverse; reverse, 0.7 % forward | 94.6 % (42.8 %) | 146 min for both | use |
| ENCSR815UVL, mammary microvascular endothelial cell, replicate 1 | total, pairs | 94.5 M | 85.4 % | 6.6 % | reverse; reverse, 0.6 % forward | 95.3 % (48.2 %) | 118 min for both | use |
| ENCSR815UVL, mammary microvascular endothelial cell, replicate 2 | total, pairs | 109.5 M | 85.6 % | 6.0 % | reverse; reverse, 0.7 % forward | 95.3 % (48.5 %) | 118 min for both | use |
| ENCSR822SUG, airway epithelial cell, replicate 1 | total, pairs | 83.6 M | 74.8 % | 10.0 % | reverse; reverse, 0.8 % forward | 95.8 % (52.4 %) | 158 min for both | use |
| ENCSR822SUG, airway epithelial cell, replicate 2 | total, pairs | 80.2 M | 83.6 % | 9.2 % | reverse; reverse, 0.7 % forward | 94.1 % (47.6 %) | 158 min for both | use |
| ENCSR853BNH, gastrocnemius medialis | total, pairs | 99.3 M | 92.2 % | 32.6 % | reverse; reverse, 2.6 % forward | 92.6 % (35.4 %) | 69 min | with care |
| ENCSR878EUT, glomerular endothelial cell, replicate 1 | total, pairs | 88.6 M | 89.4 % | 16.1 % | reverse; reverse, 0.7 % forward | 94.9 % (46.9 %) | 119 min for both | use |
| ENCSR878EUT, glomerular endothelial cell, replicate 2 | total, pairs | 106.1 M | 90.5 % | 18.1 % | reverse; reverse, 0.9 % forward | 95.6 % (47.4 %) | 119 min for both | use |
| ENCSR880EGO, SJSA1, replicate 1 | total, pairs | 99.6 M | 85.4 % | 3.7 % | reverse; reverse, 1.0 % forward | 96.4 % (44.9 %) | 131 min for both | use |
| ENCSR880EGO, SJSA1, replicate 2 | total, pairs | 95.4 M | 77.4 % | 2.4 % | reverse; reverse, 0.9 % forward | 93.5 % (42.1 %) | 131 min for both | use |
| ENCSR894WMQ, myocyte, replicate 1 | total, pairs | 86.9 M | 80.3 % | 20.6 % | reverse; reverse, 1.2 % forward | 95.5 % (42.8 %) | 142 min for both | use |
| ENCSR894WMQ, myocyte, replicate 2 | total, pairs | 113.3 M | 82.4 % | 22.1 % | reverse; reverse, 1.3 % forward | 95.7 % (43.0 %) | 142 min for both | use |
| ENCSR899IVV, activated CD4-positive, alpha-beta T cell | total, single reads | 57.4 M | 78.9 % | 0.1 % | reverse; reverse, 3.2 % forward | 96.8 % (44.1 %) | 47 min | use |
| ENCSR908ZAS, hepatocyte, replicate 1 | total, pairs | 100.3 M | 87.2 % | 12.3 % | reverse; reverse, 1.5 % forward | 95.8 % (46.3 %) | 109 min for both | use |
| ENCSR908ZAS, hepatocyte, replicate 2 | total, pairs | 112.3 M | 87.8 % | 7.2 % | reverse; reverse, 1.4 % forward | 96.3 % (46.7 %) | 109 min for both | use |
| ENCSR956ZVR, naive thymus-derived CD4-positive, alpha-beta T cell | total, single reads | 50.0 M | 76.4 % | 0.1 % | reverse; reverse, 4.6 % forward | 96.5 % (33.8 %) | 45 min | use |
| ENCSR957WSE, activated naive CD8-positive, alpha-beta T cell | total, single reads | 45.9 M | 75.8 % | 0.1 % | reverse; reverse, 3.3 % forward | 96.4 % (42.4 %) | 27 min | use |
| ENCSR964JRR, activated T-helper 17 cell | total, single reads | 54.1 M | 78.7 % | 0.1 % | reverse; reverse, 3.4 % forward | 96.6 % (42.6 %) | 28 min | use |
| ENCSR989IFF, CD8-positive, alpha-beta memory T cell | total, single reads | 50.5 M | 72.6 % | 0.2 % | reverse; reverse, 2.5 % forward | 96.6 % (46.3 %) | 35 min | use |
| ENCSR897KTO, epithelial cell of alveolus of lung, replicate 1 | total, pairs | 81.8 M | 82.5 % | 8.0 % | reverse; reverse, 1.5 % forward | 94.3 % (48.6 %) | 145 min for both | with care |
| ENCSR897KTO, epithelial cell of alveolus of lung, replicate 2 | total, pairs | 119.7 M | 82.4 % | 6.1 % | reverse; reverse, 0.7 % forward | 95.4 % (50.9 %) | 145 min for both | with care |
| ENCSR938LSP, GM23338, replicate 1 | total, pairs | 97.7 M | 78.5 % | 5.8 % | reverse; reverse, 1.9 % forward | 95.7 % (46.2 %) | 120 min for both | use |
| ENCSR938LSP, GM23338, replicate 2 | total, pairs | 98.1 M | 76.7 % | 5.0 % | reverse; reverse, 1.7 % forward | 95.1 % (46.0 %) | 120 min for both | use |
| ENCSR968WKR, bipolar neuron, replicate 1 | total, pairs | 61.5 M | 77.5 % | 12.7 % | reverse; reverse, 1.9 % forward | 94.7 % (39.7 %) | 117 min for both | use |
| ENCSR968WKR, bipolar neuron, replicate 2 | total, pairs | 80.7 M | 79.3 % | 11.7 % | reverse; reverse, 1.4 % forward | 95.9 % (40.9 %) | 117 min for both | use |
| ENCSR841QAC, HFFc6, replicate 1 | total, single reads | 97.4 M | 75.5 % | 0.1 % | reverse; reverse, 2.0 % forward | 96.5 % (49.6 %) | 172 min for all | use |
| ENCSR841QAC, HFFc6, replicate 2 | total, single reads | 96.6 M | 72.0 % | 0.2 % | reverse; reverse, 2.0 % forward | 96.2 % (48.0 %) | 172 min for all | use |
| ENCSR841QAC, HFFc6, replicate 3 | total, single reads | 100.6 M | 71.9 % | 0.2 % | reverse; reverse, 2.1 % forward | 96.3 % (50.3 %) | 172 min for all | use |
| ENCSR919QJT, H4, replicate 1 | total, pairs | 87.0 M | 52.5 % | 5.9 % | reverse; reverse, 0.6 % forward | 93.6 % (45.6 %) | 197 min for both | use |
| ENCSR919QJT, H4, replicate 2 | total, pairs | 108.8 M | 75.3 % | 7.0 % | reverse; reverse, 0.6 % forward | 95.2 % (46.8 %) | 197 min for both | use |
| ENCSR971GPJ, HT-29, replicate 1 | total, pairs | 100.8 M | 88.2 % | 6.4 % | reverse; reverse, 1.3 % forward | 94.3 % (42.8 %) | 127 min for both | use |
| ENCSR971GPJ, HT-29, replicate 2 | total, pairs | 129.2 M | 87.4 % | 6.6 % | reverse; reverse, 1.4 % forward | 94.3 % (43.2 %) | 127 min for both | use |
| ENCSR971KNW, MG63, replicate 1 | total, pairs | 54.8 M | 56.9 % | 2.3 % | reverse; reverse, 0.7 % forward | 90.6 % (39.8 %) | 135 min for both | use |
| ENCSR971KNW, MG63, replicate 2 | total, pairs | 115.8 M | 58.5 % | 1.9 % | reverse; reverse, 0.8 % forward | 94.1 % (45.0 %) | 135 min for both | use |

- **Fibroblasts of the lung, ENCSR000CPM: use the reads, but not ENCODE's sex, age and donor for replicate 1.** Its reads are of female cells, while ENCODE names one man for both replicates. [VALIDATION.md](VALIDATION.md) has the genes that show it.
- **All but the endothelial cells of the bladder, the epithelial cells of the bronchi, the smooth muscle cells of the coronary artery, the embryonic kidney ENCSR000AFA, the embryonic muscle ENCSR000AFF, the embryonic skin ENCSR000AFG, the embryonic tongue ENCSR000AFL, the embryonic temporal lobe ENCSR000AFJ, the "thyroid gland" ENCSR000AFK, the embryonic uterus ENCSR000AFN, the "cardiac myocytes" ENCSR000AAH, the epithelial cells of the kidney ENCSR000AAQ, the stem cells from fat ENCSR000CTZ, the "epithelial cells of the umbilical artery" ENCSR000AAT, the natural killer cells ENCSR357XTU, the epithelial cells of the nose, the urinary bladder ENCSR000AEV, HUES64, BLaER1, the umbilical cord and the fat ENCSR686JJB are worth using without reserve,** those with a remark of their own below apart; of the umbilical cord only replicate 1, of the brain the run with one library. They have single and paired reads, polyA and total RNA. Most have one replicate only, so nothing is known about their repeats. Where there are two, they agree at 0.90 or more by `check_run.py`, except in those named here.
- **The umbilical cord ENCSR000AFM: do not use the track of replicate 2.** 42 % of its reads in genes are on the wrong strand, against 1 to 5 % in the other stranded libraries, 25 % lie between genes and only 13 % are assigned to a gene. So most of it is DNA, by the strand about four fifths (an estimate). Its genes are still within a factor of 2 of ENCODE's for 88 %, since ENCODE counts the same reads. Replicate 1 is clean, but small, 12.3 million pairs. `check_run.py` says "only rep1" and names the DNA. Seventeen more tissues of this series (ENCSR000AEU to ENCSR000AFO) are on the list.
- **The brain ENCSR274JRR joins two sequencing runs that differ as much as two unrelated RNAs.** `check_run.py` says "use", since it sees only one replicate. In ENCODE's own tables for the two runs 35 % of the expressed genes are within a factor of 2, rank correlation 0.47; the unrelated control above gives 46 %. ENCODE warns of "low replicate concordance". Both runs hold genes of the brain (SNAP25, SYT1, PLP1) and neither the gene RPS4Y1 of the Y chromosome, so nothing points to another tissue. The smaller run (15.7 of 44.2 million pairs) has 33 times less GFAP and no HBA1; a different preparation of the library may explain it, which was not tested. We join both: 93 % of our genes are within a factor of 2 of the mean of ENCODE's two tables, 87 % of the table for the larger run alone.
- **The brain again with only the larger library** (job 7054910, `a279c26`, files ENCFF456MMS and ENCFF716WNR): 97.7 % of the expressed genes are within a factor of 2 of ENCODE's table of the same library, ENCFF272FZL, before 86.9 %. Use this run. `check_run.py` says so too since `ff4928e`.
- **The myotube ENCSR828TEI is a little lower, 91.4 %.** We join its two sequencing runs of 95 and 113 million pairs, ENCODE's table holds the second only; with ENCODE's table of the first it is 91.9 %. ENCODE's two tables are within a factor of 2 of each other for 89 %, so ours lies between them. Of its reads 89 % are copies. Worth using.
- **The brain is the only one of its kind in the list:** 10 of the 232 experiments join several sequencing runs in one replicate, and only for the brain does ENCODE also warn that they disagree. ENCODE has this warning for 10 others, about their separate replicates or without saying which: ENCSR000AFM, ENCSR000AAG, ENCSR000AFK, ENCSR000CPY, ENCSR000CUJ, ENCSR233IJT, ENCSR244ISQ, ENCSR352JCY, ENCSR584JXD and ENCSR971KNW.
- **The heart ENCSR000AEZ: use; its replicates are two different hearts.** 85 % of the expressed genes are within a factor of 2 between them, at ENCODE as well. Replicate 2 has much more of the haemoglobin of the unborn (HBG1) and more genes of dividing cells; replicate 1 has a little of liver genes (ALB, FGG), replicate 2 a trace of lung genes (SFTPC, SFTPA1). Where these traces come from is not known.
- **Epithelial cells of the bronchi, ENCSR000AAD: use each replicate alone, do not join them; they are cells of two people.** ENCODE names a man of 68 years for replicate 1 and a woman of 40 for replicate 2, and the genes of the Y chromosome fit that (RPS4Y1 54 and 0.1 TPM). 84 % of the expressed genes are within a factor of 2 between our two replicates, 83 % between ENCODE's two, and it is largely the same genes that differ (r 0.90). Replicate 1 has much more of genes of connective tissue (COL1A2, COL3A1, COL6A3, LUM), replicate 2 of genes of maturing squamous cells (KLK11, SPINK5, SERPINB4) and 114 times as much TXNIP. Some fibroblasts in replicate 1 and another state of the culture in replicate 2 would explain this; that is a guess. Against ENCODE's table of the same replicate 94 % are within a factor of 2 in both, so our run is right.
- **Urinary bladder of two embryos, ENCSR000AEV: use only replicate 1; replicate 2 also holds muscle, some skin and more blood.** 80 % of the expressed genes are within a factor of 2 between our two replicates, 78 % between ENCODE's two, and it is the same genes that differ (r 0.93). Both have the genes of the bladder at like levels (UPK1A, UPK1B, UPK2). Only replicate 2 has genes of the outer skin (KRT1, KRT10, KRT14, KRTDAP) and of young granulocytes (MPO, ELANE, PRTN3), and it has 24 times as much HBA2, a haemoglobin. Whether skin was cut out with the bladder or the libraries were mixed later is not known. `check_run.py` finds 6 of 8 genes of muscle in replicate 2, at 6 % of their level in muscle. Against ENCODE's table of the same replicate 97 and 96 % are within a factor of 2, so our run is right.
- **Frontal cortex ENCSR000AEY and occipital lobe ENCSR000AFD: good, but ENCODE has exchanged their two replicates.** Replicate 1 should be female and replicate 2 male, embryos of 20 and 22 weeks (donors ENCDO064AAA and ENCDO065AAA). In both tissues the reads say the opposite: RPS4Y1, of chromosome Y, is at 8 and 21 TPM in replicate 1 and at 0 in replicate 2, XIST at 0 to 0.1 and at 9 and 27. ENCODE's own tables of these libraries show the same. The RAMPAGE libraries ENCSR000AGM and ENCSR000AGR, made from the same RNA samples, fit the named donors, and so does the RNA-seq of the diencephalon ENCSR000AEX. So the names were probably exchanged when these two pairs of RNA-seq libraries were made or filed, not at the donors. Who joins them with other data of these donors should take replicate 1 as ENCDO065AAA and replicate 2 as ENCDO064AAA. For joined tracks it does not matter.
- **Smooth muscle cells of the coronary artery, ENCSR000AAG: use with care, best replicate 2; replicate 1 looks more like connective tissue.** They are cultures of a woman of 53 and a man of 55 years, and the genes of the Y chromosome fit that. 64 % of the expressed genes are within a factor of 2 between our two replicates, 62 % between ENCODE's two, and it is the same genes that differ (r 0.95). ENCODE warns of it too. TAGLN and ACTA2, genes of smooth muscle, are 29 and 6 times as strong in replicate 2; replicate 1 has more of ADH1B, CFD, MME and DCN, which are common in fibroblasts. MYH11, the gene of mature smooth muscle, is almost absent in both. Against ENCODE's table of the same replicate 92 and 95 % are within a factor of 2, so our run is right.
- **Embryonic kidney, the metanephros ENCSR000AFA: use only replicate 1; replicate 2 also holds some muscle.** ACTA1, MYH3, MYH8, CKM and MYL1, genes of skeletal muscle, are at 170 to 210 TPM in replicate 2 and under 1 in replicate 1; ENCODE's tables show it too (ACTA1 168 and 0.02). By `check_run.py` it is 7 % of the level in muscle. The RAMPAGE data of the same tissue, ENCSR000AGO, have it in replicate 2 as well, so the muscle was in the tissue or its RNA and did not come with one library. Both replicates have the genes of the young kidney (PAX2, LHX1, WT1), and 89 % of the expressed genes are within a factor of 2 between them.
- **Embryonic stomach ENCSR000AFI: use; replicate 1 holds a trace of male RNA.** ENCODE names a female embryo for replicate 1 and a male one for replicate 2, and the reads fit. But seven genes of chromosome Y are also in replicate 1, each at 5 to 8 % of their level in replicate 2, and three of them that we looked up are there in ENCODE's table too. That is too little to change the track much; where it comes from is not known.
- **Embryonic skeletal muscle ENCSR000AFF: use with care, best replicate 2; replicate 1 probably also holds a little placenta.** Eight genes that are strong in the placenta (among them CSH1, CSH2, CGA, CYP19A1 and KISS1) are at 1 to 15 TPM in replicate 1 and at 0 in replicate 2; ENCODE's tables show it too (CSH1 17 and 0). Both replicates have the genes of young muscle (MYH3, MYH8, CKM), about twice as strong in replicate 1. They are two embryos, a female one of 19 weeks and a male one of 22, and the reads fit that. 83 % of the expressed genes are within a factor of 2 between our two replicates, and the same share between ENCODE's two. How the placenta came in is not known. `check_run.py` finds 8 of 8 genes of the placenta in replicate 1. Against ENCODE's table of the same replicate 94 and 92 % are within a factor of 2, so our run is right.
- **Embryonic skin ENCSR000AFG: use only replicate 1; replicate 2 also holds muscle.** ACTA1, MYH3, CKM and MYL1, genes of skeletal muscle, are at 50 to 210 TPM in replicate 2 and under 2 in replicate 1; ENCODE's tables show it too (ACTA1 48 and 0.2). The RAMPAGE data of the same tissue, ENCSR000AGU, have it in replicate 2 as well. Muscle lies close under the skin, so it was probably cut out with it. Both replicates have the genes of the outer skin (KRT1, KRT5, KRT10) at like levels. 87 % of the expressed genes are within a factor of 2 between our two replicates and between ENCODE's two.
- **Embryonic tongue ENCSR000AFL: use with care, best replicate 2.** We placed 67 and 75 % of the raw reads, ENCODE 89 % of those of replicate 1. Our filter for low base quality explains most of it: it leaves out 26 and 19 % of the pairs, in the temporal lobe about 5 %; [without it](#rna-no-filter) we place 88 % of both. Of what replicate 1 holds, 2 % by TPM is from protein coding genes, in replicate 2 it is 15 %; the rest is mostly RN7SL and RN7SK, and 89 % of its reads are copies. Replicate 1 has more of the surface of the tongue (SPRR3, KRTDAP) for its protein coding genes. 74 % of the expressed genes are within a factor of 2 between our two replicates, 72 % between ENCODE's two. Against ENCODE's table of the same replicate it is 87 and 93 %.
- **Embryonic temporal lobe ENCSR000AFJ: use, best replicate 2.** Replicate 1 is small, 31 million pairs against 142, and has less than 2 % of its TPM in protein coding genes. Only replicate 1 has much TTR, a gene of the choroid plexus, so a little of that tissue was probably cut out with it. 81 % of the expressed genes are within a factor of 2 between our two replicates, 80 % between ENCODE's two. Genes of small RNA have 72 % of the counted reads of replicate 1 and 42 % of replicate 2: scale the tracks by the other genes.
- **Epithelial cells of the nose, ENCSR000AAL: use each replicate alone, do not join them; they are cells of two people.** ENCODE names a woman of 70 years and a man of 46, and the reads fit that. 70 % of the expressed genes are within a factor of 2 between our two replicates, 69 % between ENCODE's two, and it is the same genes that differ (r 0.95). Replicate 1 has much more FN1, VCAN and C3, replicate 2 more genes of keratinising cells (KRT81, KRT33B, LCE3D). Against ENCODE's table of the same replicate 97 and 94 % are within a factor of 2, so our run is right. The run needed a second start: the step `quality` took 48 GB of memory for replicate 2, more than a worker has.
- **"Thyroid gland" ENCSR000AFK: do not use it as thyroid; neither replicate holds that organ.** The genes of the thyroid are absent in both (TG 0.2 and 0.1 TPM, TPO, TSHR and PAX8 under 1), in ENCODE's tables too (TG 0.17 and 0.14). ENCODE made RAMPAGE from the same two samples, ENCSR000AGY: TG has 38 and 14 counted ends per million there, in two other thyroid glands about 27,000. Replicate 2 has genes of a salivary gland (ZG16B 134, MUC7 43, SMR3B 14) and of muscle (CKM 142, ACTA1 69). Replicate 1 has genes of vessels as in lymph nodes or liver (CLEC4M, CLEC4G, STAB2, MARCO) and of B cells, but no ALB, so probably lymph node. `check_run.py` said "with care" at first; since `9b8e4fb` it asks for the genes of the named organ and says "do not use".
- **Embryonic uterus ENCSR000AFN: use replicate 2; replicate 1 with care, it probably also holds ovary.** Genes of young egg cells (DDX4, MAEL, SYCP3, NLRP5) are at 7 to 12 TPM in replicate 1 and at 0.2 or less in replicate 2; ENCODE's tables show it too (3 to 4 and 0.1 or less). Both have genes of the uterus (ESR1, HOXA11, DES). `check_run.py` says "use" for both.
- **"Epithelial cells of the umbilical artery" ENCSR000AAT are endothelial cells, use them only under that name.** They have the genes of vessels (PECAM1, CDH5, VWF) and none of eight genes of epithelial cells, see [VALIDATION.md](VALIDATION.md). The data are good. This entry said at first that they hold what their name says; that was wrong.
- **Natural killer cells ENCSR357XTU: use with care, they also hold B cells,** probably a tenth to a fifth of the RNA, see [VALIDATION.md](VALIDATION.md).
- **The eye ENCSR000AFO and the regulatory T cells ENCSR077EAM hold what their names say:** genes of the lens and the retina, and FOXP3 with CTLA4. The sexes that ENCODE names fit in all five experiments of this round.
- **"Regular cardiac myocyte" ENCSR000AAH: do not use it as heart muscle.** The genes of heart muscle are absent in both replicates (TNNT2, TNNI3, MYH6, MYH7, ACTC1, MYL2, MYL7, RYR2: 0.0 TPM), in ENCODE's tables too. They are cultured cells of two people, with genes of connective tissue (COL1A1, COL3A1, VIM); that such cells lose the genes of muscle in culture is a possible reason, not checked. The sexes fit. 72 % of the expressed genes are within a factor of 2 between our two replicates, 71 % between ENCODE's two, so do not join them. `check_run.py` said "with care" at first and says "do not use" since `65eb9a7`, which asks for the genes of the kind of cell too; with it all 96 finished RNA-seq runs were checked again, and only this one, ENCSR000AAT and ENCSR357XTU changed.
- **Epithelial cells of the kidney ENCSR000AAQ and stem cells from fat ENCSR000CTZ: use each replicate alone, do not join them; each is from two people.** Of the kidney 58 % of the expressed genes are within a factor of 2 between our two replicates, 58 % between ENCODE's; replicate 1 has more genes of the kidney (CDH16, KCNJ1), replicate 2 is male, as ENCODE says, and grows more. Of the stem cells it is 75 and 75 %; replicate 1 grows more, replicate 2 makes more collagen and fat. In both it is the same genes that differ at ENCODE (r 0.96 and 0.97).
- **The upper lobe of the lung ENCSR816IZA** has the genes of the lung (SFTPC 12,000 TPM, SFTPB, AGER).
- **Endothelial cells of the bladder, ENCSR000AAB: use each replicate alone, do not join them.** 70 % of the expressed genes are within a factor of 2 between our two replicates, 71 % between ENCODE's two, and it is the same genes that differ (r 0.93). Genes of the lymph vessels (PROX1, PDPN, RELN) are 80 to 270 times as strong in replicate 1. So replicate 1 probably holds many cells of lymph vessels and replicate 2 few; LYVE1, another such gene, does not fit, it is low in both and higher in replicate 2. Against ENCODE's table of the same replicate 96 and 93 % are within a factor of 2, so our run is right.
- **Karpas-422, ENCSR314LXG: its two replicates differ, and they do so at ENCODE as well.** 74 % of the expressed genes are within a factor of 2 between our two replicates, 72 % between ENCODE's two. The rank correlation of the expressed genes is 0.91 and 0.90. The differences are largely the same genes (r 0.85 between ours and ENCODE's). So it is the libraries, not our run. Genes of B cells are high in both and no gene of the Y chromosome is seen, so nothing points to a wrong sample. Of the reads 83 and 85 % are copies. Use both replicates together, and no small differences between them. `check_run.py` says "use" since `51d3937`, their agreement is 0.91.
- **K562, ENCSR000CPY: use with care, and only as RNA of the chromatin, not of the whole cell.** ENCODE names the chromatin fraction; 76 and 69 % of the reads lie in introns, as one expects of RNA that is still being made. 50 % of the expressed genes are within a factor of 2 between our two replicates, 49 % between ENCODE's two, and it is the same genes that differ (r 0.96). Replicate 3 has three to four times as much of the genes of dividing cells (TOP2A, MKI67). Against ENCODE's table of the same replicate both have 94 % within a factor of 2, so our run is right. Both have the genes of K562 (HBG1, HBE1, GATA1) and none of the Y chromosome.
- **Fourteen of the 232 experiments hold RNA of a part of the cell:** nine of the nucleus, three of the cytosol, one of the chromatin, one of the nucleolus (ENCSR000CVT, not run yet). The table names the part since 29 December; before, 12 finished ones stood there like whole cells. `checks.tsv` still names only the cells.
- **Smooth muscle cells of the umbilical artery ENCSR000AAU: use, but better each replicate alone; they are cells of two newborns.** 80 % of the expressed genes are within a factor of 2 between our two replicates, 79 % between ENCODE's two, and it is largely the same genes that differ (r 0.93). Both have genes of smooth muscle (ACTA2, TAGLN, CALD1, MYLK), but no MYH11, a gene of mature smooth muscle. Of replicate 1 only 7 % by TPM is from protein coding genes, of replicate 2 31 %; the rest is mostly RN7SL1 and RN7SL2. The sexes fit.
- **Cells of lymph vessels ENCSR000AAJ and of the breast ENCSR020YQE hold what their names say:** PROX1, LYVE1 and FLT4 with PECAM1, and KRT5, KRT14 and TP63. The first are cells of a woman of 45 years and a boy of 6, the reads fit that, and 91 % of the expressed genes are within a factor of 2 between the two; of the second it is 88 %.
- **Endothelial cells of the lung's small vessels ENCSR000AAP: use, but better each replicate alone; they are cells of two people,** a man of 63 years and a woman of 55, and the reads fit that. 84 % of the expressed genes are within a factor of 2 between our two replicates and between ENCODE's two, and it is the same genes that differ (r 0.96). Both have the genes of vessels (PECAM1, CDH5, VWF) and none of epithelium or blood. Only 5 % by TPM is from protein coding genes; RN7SL1 and RN7SL2 alone have about 70 %. Against ENCODE's table of the same replicate both have 93 % within a factor of 2. The run needed a second start: the step `quality` ran out of memory at 48 GB; with 96 GB it ended well (job 7060796).
- **The testis ENCSR029KNZ holds what its name says:** PRM1, PRM2 and TNP1 of ripening sperm, INSL3 of the Leydig cells.
- <a id="rna-recheck"></a>**All 104 finished runs were checked again on 29 December, and ten verdicts changed,** nine that the lead had found and ENCSR000AAR, new in this round. Until then a few genes of small RNA (RN7SL1, RN7SL2, RN7SK, RMRP, RPPH1) counted in the levels of all others, and libraries with different shares of them seemed to agree badly. Now the levels are measured among the protein coding genes.
  - "With care" became "use" in seven: ENCSR000AAB, ENCSR000AAD, ENCSR000AAL, ENCSR000AAP, ENCSR000AAR, ENCSR000AFJ and ENCSR314LXG.
  - "With care" became "only rep1" in three, whose replicate 2 holds muscle: ENCSR000AEV, ENCSR000AFA and ENCSR000AFG.
  - The advice below to use each replicate alone stays where the two come from two people: it rests on the genes that differ, not on the old agreement.
  - **One new hint was false:** the script named brain in replicate 2 of the umbilical cord ENCSR000AFM, which is mostly DNA, so that every gene has a few reads. Its genes of the brain are as low as in replicate 1 (SNAP25 2.2 and 2.4 TPM). Since `2a90a6a` the script looks for no other organ in such a library; checked again, the hint is gone and the verdict the same, only replicate 1.
- **Epithelial cells of the trachea ENCSR000AAR: use, but better each replicate alone; they are cells of two people,** men of 21 and 68 years. 76 % of the expressed genes are within a factor of 2 between our two replicates, 76 % between ENCODE's two, and it is the same genes that differ (r 0.94). Both have genes of basal cells of the airways (KRT5, KRT14, TP63). Replicate 1 has much more FN1, MMP7 and CXCL8, replicate 2 more LGALS7, S100P and AGR2. Only 57 to 62 % of the raw reads have one place.
- **Endothelial cells of a vein ENCSR000CUG, the B cell lymphoma OCI-LY7 ENCSR073XFZ and activated T cells ENCSR111PSY hold what their names say:** PECAM1, CDH5 and VWF; CD19, MS4A1 and CD79A; CD3E with IL2 and IFNG. In replicate 1 of ENCSR000CUG do not trust the level of the histone gene H4C15, 11,051 TPM among the protein coding genes against 5 at ENCODE: genes of this family are nearly alike, so the reads can be shared out differently.
- **Smooth muscle cells made from the stem cells H9, ENCSR052FJA: use with care; the culture probably also holds epithelial cells.** Both replicates have genes of smooth muscle (ACTA2 929 and 940 TPM, TAGLN 652 and 698, ACTG2, CNN1), no MYH11, and also genes of the basal epithelium (KRT14 131 and 93, KRT17 622 and 525, KRT5 93 and 68, TP63 12 and 10). ENCODE's tables show it too (KRT14 77 and 52, KRT5 46 and 34, TP63 6 and 6). `check_run.py` says "use". Between our two replicates 85 % of the expressed genes are within a factor of 2, 84 % between ENCODE's.
- **Five more hold what their names say, and the sexes fit:** the liver ENCSR000AEU (ALB, APOA1, HP), mononuclear cells of the blood ENCSR000CUT (LYZ, CD14, CD3E, MS4A1), the right ventricle of the heart ENCSR132VGJ (MYH7, TNNT2, MYL2), the posterior vena cava ENCSR149AHS (MYH11, ACTA2, DES) and activated T cells ENCSR152FDX (CD3E, CD4, IL2RA). The two livers are of a girl of 6 years and a man of 32; 89 % of the expressed genes are within a factor of 2 between them, and enzymes that break down drugs are much stronger in the man (CYP2B6 50 times, CYP3A4 15 times), at ENCODE too for CYP2B6. Of ENCSR000CUT 72 % of the reads are copies.
- **Fibroblasts of the heart's atrium ENCSR110BDY: use with care, they probably also hold a few cells of vessels.** `check_run.py` finds 7 of 8 genes of endothelial cells in replicate 1. They are low, and about the same in both replicates: PECAM1 5 TPM, CDH5 4; ENCODE's tables show them too. Most of the RNA is of fibroblasts (COL1A1, DCN, PDGFRA, TCF21). 81 % of the expressed genes are within a factor of 2 between our two replicates, 80 % between ENCODE's; both are of the same boy of 2 years.
- **Six more hold what their names say, and the sexes fit where ENCODE names one:** the skin of the lower belly ENCSR450ENK (KRT1, KRT10, KRT14, DCD), blood progenitor cells made in culture ENCSR000CUA (CD34, KIT, GATA2, MPO, no CD3E), the right lobe of the liver ENCSR226KML (ALB, APOA1, CYP3A4), the placenta ENCSR244HHV (CSH1, CGA, CYP19A1), the tibial nerve ENCSR272UNO (MPZ, PMP22, SOX10) and activated T cells ENCSR282GZU (CD8A, CD8B, GZMB). Only 7 and 8 % by TPM of ENCSR000CUA and ENCSR272UNO is from protein coding genes; scale their tracks by the genes that are not small RNA.
- **Mesangial cells of the kidney ENCSR198TKA: use with care; both replicates also have genes of the kidney's epithelium, and they differ from each other.** Mesangial cells are not epithelium, yet both have PAX8 (161 and 350 TPM among the protein coding genes), LHX1, KRT8 and KRT19; replicate 2 also has CDH16 (88), which the epithelial cells of the kidney's cortex ENCSR000AAQ have too. ENCODE's tables show the same. Whether other cells are in the culture or the cells themselves changed is not known. Replicate 1 divides much more (TOP2A 110 against 6). 67 % of the expressed genes are within a factor of 2 between our two replicates, 68 % between ENCODE's two, and it is the same genes that differ (r 0.96). They are of two donors; for the second ENCODE names no sex, its reads have no gene of the Y chromosome.
- **Pericytes of the placenta ENCSR000CTX: use with care, and better each replicate alone; they are cells of two newborns.** 69 % of the expressed genes are within a factor of 2 between our two replicates, 68 % between ENCODE's two, and it is the same genes that differ (r 0.96). Only replicate 2 divides (TOP2A 113 against 2), and it has much more MMP1 and RGS4. Both have genes of pericytes (PDGFRB, CSPG4, MCAM) and none of the placenta's own cells (CGA), of vessels or of blood. The sexes fit, a girl and a boy.
- **Smooth muscle cells of the trachea ENCSR000AAS: use, but better each replicate alone; they are cells of two men,** of 56 and 28 years. 81 % of the expressed genes are within a factor of 2 between our two replicates, 79 % between ENCODE's two, and it is largely the same genes that differ (r 0.93). Replicate 2 divides more. The genes of smooth muscle are weak (ACTA2 90 and 54 TPM among the protein coding genes, no MYH11), as in the cells of the bronchi ENCSR000AAE (72 and 39); in the umbilical artery ENCSR000AAU ACTA2 has 2,699 and 966. MYLK is strong.
- **Four more hold what their names say:** the skin of the lower leg ENCSR321PGV (KRT1, KRT10, KRT14, DCD), memory T cells ENCSR297AZN (CD3E, CD4, IL7R, no CD8A), stem cells of the umbilical cord ENCSR000CUO (THY1, NT5E, COL1A1, no PTPRC) and cells of the epicardium made from the stem cells H9 ENCSR168PXI (WT1, UPK3B, KRT19, no POU5F1). The sexes fit; in ENCSR168PXI, a female line, XIST is silent and no gene of the Y chromosome is seen. The two donors of ENCSR000CUO have 90 % of the expressed genes within a factor of 2, the three replicates of ENCSR168PXI are nearly the same.
- **The prostate ENCSR495HDM also holds testis: do not use it.** `check_run.py` finds 7 of 8 genes of the testis. Among the protein coding genes PRM1 has 975 TPM, PRM2 300, TNP1 218, DDX4 34 and INSL3 97; that is 11 to 13 % of the level in the testis ENCSR029KNZ for the first three, 40 and 63 % for the last two. ENCODE's own table shows the same (PRM1 945, INSL3 111), so it is in the reads and not from our steps; ENCODE has no warning. The genes of the prostate are strong too (KLK3, KLK2, MSMB). **The RAMPAGE prostate ENCSR655HUL, which also holds testis, is from the same donor, and so is this testis.** Two kinds of library with the same fault point to the tissue or its RNA, not to a mix-up in sequencing; that is not proven.
- **Epithelial cells of the kidney's proximal tubule ENCSR118TVR: use, but better each replicate alone; they are cells of two donors.** 79 % of the expressed genes are within a factor of 2 between our two replicates, 78 % between ENCODE's two, and it is largely the same genes that differ (r 0.87). Both have genes of kidney epithelium (PAX8, KRT8, KRT19), but not those of the working tubule (CUBN, LRP2, SLC34A1 0 or 1 TPM), as in the cultured cells of the kidney's cortex ENCSR000AAQ. ENCODE names no sex; the reads of both are of male cells.
- **Smooth muscle cells of the uterus ENCSR000AAV: use, but better each replicate alone; they are cells of two women,** of 50 and 48 years. 85 % of the expressed genes are within a factor of 2 between our two replicates and also between ENCODE's two, and it is the same genes that differ (r 0.94). Both have DES, ESR1, PGR and HOXA11, which fit the uterus, with ACTA2 and TAGLN, and no MYH11.
- **Neural progenitor cells made from the stem cells H9 ENCSR244ISQ: use.** 76 % of the expressed genes are within a factor of 2 between our two replicates, 75 % between ENCODE's two, for which ENCODE itself warns of low agreement; it is largely the same genes that differ (r 0.92). Both have SOX2, PAX6, NES and OTX2, few genes of ripe neurons and almost no POU5F1 (11 and 8 TPM).
- **Three more hold what their names say, and the sexes fit:** T cells ENCSR336VTK (CD3E, IL7R, CD4 and CD8A; MS4A1 19 TPM, so perhaps a few B cells), cartilage cells of the knee ENCSR000CUE (ACAN, SOX9, COMP, PRG4; almost no COL2A1, as is usual in culture; 93 % of the expressed genes within a factor of 2 between a woman and a man) and the lining of the gallbladder ENCSR343XXH (MUC5B, KRT19, SOX17, HNF1B).
- **Osteoblasts ENCSR000CUF: use the reads, but not ENCODE's sex, age and donor; the two donors look exchanged.** ENCODE names a woman of 56 years for replicate 1 and a man of 62 for replicate 2; the reads say the opposite (RPS4Y1 11.6 and 0.0 TPM, XIST 0.0 and 4.3). ENCODE's own tables show the same, and our files belong to the replicates that ENCODE names. The CAGE of the same two samples, ENCSR000CKK, has the same exchange, see [VALIDATION.md](VALIDATION.md), so it was probably made before the libraries. The cells fit their name (COL1A1, RUNX2, IBSP), and 95 % of the expressed genes are within a factor of 2 between the two. Only 4 % by TPM is from protein coding genes; scale the tracks by the genes that are not small RNA.
- **Beta cells of the pancreas made from the stem cells H9 ENCSR352JCY: use with care, each replicate alone; both are mixtures.** Both have genes of beta cells (INS 2,295 and 5,693 TPM among the protein coding genes, SLC30A8, NKX6-1), but also GCG of the alpha cells (5,790 and 5,521) and SST of the delta cells. Replicate 1 also has genes of the neural crest and of pigment cells (ZIC1 207, PMEL 124, TYRP1 80, PAX3 59), which replicate 2 lacks. Replicate 2 has more genes of the liver and the intestine (AFP 298 against 41, VIL1, CDX2). 74 % of the expressed genes are within a factor of 2 between our two replicates, 75 % between ENCODE's two, for which ENCODE itself warns of low agreement; it is the same genes that differ (r 0.98).
- **Stem cells of the bone marrow ENCSR000CUD: use, but better each replicate alone; they are cells of two people,** a woman of 60 years and a man of 57, and the reads fit that. 79 % of the expressed genes are within a factor of 2 between our two replicates and between ENCODE's two, and it is the same genes that differ (r 0.96). Both have NT5E, ENG, THY1 and COL1A1 and no PTPRC. Replicate 1 divides more (TOP2A 97 against 19), replicate 2 has much more CD36 and LEPR. In replicate 1 do not trust the levels of histone genes such as H3C15, 6,124 TPM against 656 at ENCODE.
- **Three more hold what their names say, and the sexes fit:** fibroblasts of the skin ENCSR000CUH (COL1A1, DCN, PDGFRA, TWIST2; two women, 87 % of the expressed genes within a factor of 2), the left lobe of the liver ENCSR357BYU (ALB, APOA1, HP, CYP3A4) and the lower lobe of the right lung ENCSR825UXP (SFTPC, SFTPB, AGER, SCGB1A1).
- **Tumour cells of the cerebellum Daoy ENCSR254JJM: use.** 85 % of the expressed genes are within a factor of 2 between our two replicates, 83 % between ENCODE's two. The genes looked at do not prove that the cells are Daoy, and none speaks against it. They are from a boy, but RPS4Y1 has only about 5 TPM and DDX3Y 1 or less, so the cells have probably lost much of chromosome Y.
- **Astrocytes ENCSR233IJT: use with care, better not at all as astrocytes.**
  - **Many reads are not human.** 47 % of the trimmed reads of replicate 1 and 68 % of replicate 2 fit nowhere in the human genome. In a sample of 50,000 of these from each, 68 % of the bases are G or C, and the start of the 16S gene of bacteria is among the most frequent sequences. So they are probably of bacteria. Which ones is not known: of 14 bacteria tried, six of them mycoplasmas, none has more than 1.1 % of the reads. The human reads still agree with ENCODE, 91.5 and 91.0 % of the expressed genes within a factor of 2, but 94 to 96 % are copies.
  - **The cells do not look like astrocytes.** GFAP has 0 and 7 TPM among the protein coding genes, S100B, AQP4 and ALDH1L1 have none, while COL1A1 has 10,791 and 10,088 and ACTA2 3,823 and 4,222, as in cells of connective tissue. ENCODE's tables show the same. Cells called astrocytes can lose such genes in culture, so a wrong sample is not proven.
  - 69 % of the expressed genes are within a factor of 2 between our two replicates, 67 % between ENCODE's two; ENCODE itself warns of low depth and low agreement.
- **The vagina ENCSR146LBD: use with care; only 36 % of the raw reads have one place.** 62 % of the trimmed ones have several. RN7SL2, a small RNA with many copies in the genome, has 51 % of all TPM, which can explain much of this (the reads themselves were not looked up). The tissue fits its name (KRT13, KRT5, TP63, SPRR3, DES, ESR1, HOXA13), and 93.0 % of the expressed genes agree with ENCODE.
- **Osteocytes made from the stem cells H9 ENCSR413QAL: use, but rather as cells that build bone.** COL1A1 is very strong (24,869 TPM), RUNX2 and ALPL are there, but the genes of ripe osteocytes are absent (DMP1, SOST, MEPE, FGF23). The two replicates are nearly the same, 98 % within a factor of 2.
- **Four more hold what their names say, and the sexes fit:** activated memory T cells ENCSR401DHH (CD3E, CD4, IL2RA), T helper 2 cells ENCSR341VFG (GATA3, IL4, IL5, IL13), activated B cells ENCSR398REC (CD19, MS4A1, CD79A) and pigment cells of the skin ENCSR000CUQ (PMEL, TYR, TYRP1, MITF, SOX10; two boys, 91 % of the expressed genes within a factor of 2). Of ENCSR000CUQ only 4 and 9 % by TPM is from protein coding genes; scale its tracks by the genes that are not small RNA.
- **Tumour cells of a melanoma RPMI7951 ENCSR320BRR: use.** The genes of pigment cells are nearly silent (PMEL 1 TPM, MLANA 0, MITF 4) and AXL is strong, at ENCODE too; some melanomas have lost their pigment genes, so this alone does not speak against the name. 95 % of the expressed genes are within a factor of 2 between the replicates.
- **The thoracic aorta ENCSR429EWK: use; it holds a trace of what is probably stomach.** The genes of the aorta are strong (MYH11 2,401 TPM among the protein coding genes, ACTA2 4,578, ELN 4,141). But TFF1 has 56 TPM, PGC 25, MUC5AC 22 and GKN1 11, at ENCODE too, so they are in the reads and not from our steps. In the fat ENCSR686JJB, which holds stomach, TFF1 has 1,038 and GKN1 2,338. ENCODE also has a stomach of the same man from the same laboratory; whether the trace came from there is not known. Only 91.0 % of the expressed genes are within a factor of 2 of ENCODE, one of the lower values; the cause was not looked up.
- **Smooth muscle cells of the uterus ENCSR371VGV, called myometrial cells: use.** HOXA10, HOXA11 and the receptor OXTR (68 and 73 TPM) fit the uterus, ACTA2 and TAGLN fit smooth muscle; MYH11 is absent, as in the other cultured smooth muscle cells looked at. KRT8, KRT18 and KRT19 are strong (476 to 1,051), but EPCAM and CDH1 have 0 to 2, so nothing else speaks for epithelium. Both replicates are of one woman; XIST is nearly silent (2.5 and 0.7 TPM of all genes) and the genes of chromosome Y are absent. 86 % of the expressed genes are within a factor of 2 between our two replicates, 85 % between ENCODE's two. Of replicate 2 only 8 % by TPM is from protein coding genes; scale its tracks by the genes that are not small RNA.
- **Fibroblasts of the heart's ventricle ENCSR369RVN: use; a few cells of vessels may be among them.** COL1A1, DCN, PDGFRA, TCF21, TBX20 and GATA4 fit. Genes of vessels are low (PECAM1 20 and 31 TPM, CDH5 12 and 14), CDH5 about half as strong as in the fibroblasts of the atrium ENCSR110BDY. ENCODE names no sex for the donor of replicate 2; its reads are of male cells. 90 % of the expressed genes are within a factor of 2 between the replicates.
- **Epithelial cells of the kidney ENCSR373BDG: use.** PAX8, LHX1, EPCAM, KRT7 and KRT18 fit; the genes of the working tubule are nearly absent (LRP2 and AQP1 at most 7 TPM), as in the other cultured cells of the kidney. ENCODE names two boys, and both replicates are male; 91 % of the expressed genes are within a factor of 2 between them.
- **Six more hold what their names say, and the sexes fit:** the muscle cells in culture LHCN-M2 ENCSR332DBS (MYOD1, MYF5, CDH15, DES, and TERT, with which the line was made immortal; 94 % within a factor of 2 between the replicates), T cells ENCSR411MUF (CD3E, CD4, no CD8A) and ENCSR501DTN (CD3E, CD8A, CD8B, no CD4), naive T cells ENCSR692DIM (CD8A, CD8B, CCR7, SELL, LEF1), the breast ENCSR438YPF (ANKRD30A, PIP, KRT5, KRT14, ESR1, and ADIPOQ of fat) and the inner lining of the esophagus ENCSR474TRG (KRT13, KRT4, KRT5, CRNN). Of ENCSR438YPF only 10 % by TPM is from protein coding genes; scale its tracks by the genes that are not small RNA.
- **Satellite cells of the muscle ENCSR000CUI: use only replicate 2, and with care.** Replicate 1 has almost no genes of muscle cells (MYOD1 and MYF5 3 TPM among the protein coding genes, CHRNA1 3, DES 65), but those of connective tissue (COL1A1 1,550, DCN 836). Replicate 2 has some more (MYF5 14, MYOG 27, CHRNA1 25, DES 348), yet far less than the muscle cells in culture LHCN-M2 (MYF5 747 and 501, CHRNA1 428 and 610), and as much collagen as replicate 1. So both probably hold many fibroblasts. ENCODE's tables show the same. PAX7 is absent in both. The sexes fit, a woman of 64 and a man of 21 years. Only 6 and 8 % by TPM is from protein coding genes; scale the tracks by the genes that are not small RNA.
- **Fibroblasts of the aorta's outer layer ENCSR000CUJ: use with care, each replicate alone, and not with ENCODE's sex, age and donor.**
  - **The two donors look exchanged.** ENCODE names a woman of 24 years for replicate 1 and a man of 47 for replicate 2; the reads say the opposite (RPS4Y1 44.1 and 0.0 TPM, XIST 0.2 and 20.6), at ENCODE too. The CAGE of the same two samples, ENCSR000CKF, has the same exchange, see [VALIDATION.md](VALIDATION.md), so it was probably made before the libraries.
  - **They differ much:** 57 % of the expressed genes are within a factor of 2 between our two replicates, 55 % between ENCODE's two, and it is the same genes that differ (r 0.91). Both are of fibroblasts (COL1A1, DCN, PDGFRA); replicate 2 divides more (TOP2A 104 against 22).
  - **Replicate 1 is the poorer library:** only 49.5 % of its raw reads have one place, about 30 % of the trimmed ones fit nowhere in the genome, 94 % are copies, and 89.9 % of the expressed genes agree with ENCODE. Many of the reads without a place are of bacteria: of 60 taken at random, NCBI's BLAST (megablast against nt) places 25 in bacteria, 15 of them in the genus Bosea and its close relative Allobosea. Two are human, two of the added control phiX174, one is ribosomal RNA, and 30 have no hit, so what these are stays open. The best hits agree at 82 to 99 %, so the exact species is probably not in the database. When the bacteria came in is not known. They fit nowhere in the human genome, so they cost depth and do not add to the tracks (job 7062498 took the sample).
- **Fibroblasts of the pericardium ENCSR362HMX: use, but better each replicate alone, and not with ENCODE's sex, age and donor for replicate 1.** ENCODE names a girl for it, its reads are of male cells, as in the RAMPAGE of the same sample ENCSR419VNG. For replicate 2 ENCODE names no sex; its reads are male too. 75 % of the expressed genes are within a factor of 2 between our two replicates and also between ENCODE's two. Both have COL1A1, DCN, WT1 and GATA4; TBX20 (1 and 35 TPM), TCF21 (5 and 49) and ACTA2 (96 and 1,610) are much stronger in replicate 2.
- **Five more hold what their names say, and nothing speaks against the sexes:** the tumour cells of the colon Caco-2 ENCSR469WPG (CDX2, VIL1, APOA1, CDH17; no gene of chromosome Y is seen although the donor was a man, so the cells have probably lost it), T helper 1 cells ENCSR475KPG (CD4, TBX21, IFNG), the fat under the skin ENCSR504NIU (ADIPOQ, PLIN1, LEP, FABP4, and none of the stomach genes of ENCSR686JJB), the inner lining of the colon ENCSR516BJM (CDX2, CA1, MUC2, KRT20) and the heart's left ventricle ENCSR516TTH (MYH7, MYL2, TNNT2). The replicates of the first two are nearly the same, 98 % within a factor of 2. Of ENCSR504NIU only 12 % by TPM is from protein coding genes, and 28 % of its reads are ribosomal.
- **Fibroblasts of the placenta ENCSR000CUL: use, but not ENCODE's sex for replicate 1, which probably holds cells of two people.** ENCODE names a boy. The reads have XIST (2.1 TPM) and also a little of eight genes of chromosome Y (RPS4Y1 34 TPM among the protein coding genes, in male cells of this list mostly 250 to 700), at ENCODE too. So most cells are female and a few male, as when cells of the mother and of her son grow together; this was not proven. Replicate 2 is female, as named. Both have COL1A1, PDGFRB, HAND2 and ACTA2. 88 % of the expressed genes are within a factor of 2 between the replicates, and it is the same genes that differ at ENCODE (r 0.89). Only 3 and 4 % by TPM is from protein coding genes, scale the tracks by the genes that are not small RNA.
- **Precursors of fat cells ENCSR000CUM: use, but not ENCODE's sex, age and donor for replicate 2.** ENCODE names a man of 65 years, the reads are of female cells, as in the CAGE of the same sample ENCSR000CKQ. PPARG (157 and 104 TPM) and PDGFRA fit. 86 % of the expressed genes are within a factor of 2 between the replicates. Only 6 and 3 % by TPM is from protein coding genes; scale the tracks as above.
- **Epithelial cells of the placenta's amnion ENCSR000CUP: use, but better each replicate alone.** 77 % of the expressed genes are within a factor of 2 between our two replicates and also between ENCODE's two, and it is the same genes that differ (r 0.88). Both have KRT7, KRT8, KRT18 and KRT19. Replicate 1 is richer in KRT14 (2,564 against 123 TPM) and CDH1 (62 against 5), replicate 2 in collagen (COL1A1 4,059 against 2,280). The sexes fit. Of replicate 2 only 3 % by TPM is from protein coding genes.
- **Two tissues with much ribosomal RNA, both use with care, from the same woman of 53 years:** the Peyer's patch ENCSR544SAU (38 % of the reads) and the auricle of the right atrium ENCSR571RXE (47 %), most of it from the mitochondria. 94.3 and 95.4 % of the expressed genes agree with ENCODE all the same. ENCSR544SAU shows the small intestine (APOA4, FABP6, DEFA5, VIL1), but hardly any B cells (MS4A1 10 TPM, CR2 1), of which a Peyer's patch is full; take it as small intestine. ENCSR571RXE has the genes of the atrium (NPPA, MYL7, MYH6).
- **"Mucosa of descending colon" ENCSR674KHG: use, but it holds much muscle.** DES has 4,571 TPM and MYH11 4,744, beside genes of the inner lining (CA1 1,068, MUC2 593, KRT20 500). In the lining of the colon ENCSR516BJM DES has 21.
- **Embryonic stem cells H7 ENCSR490SQH: use; in replicate 2 some cells have begun to change.** POU5F1, LIN28A and DNMT3B are strong in both, but replicate 2 has more of the genes of early endoderm (CER1 894 against 170 TPM, SOX17 40 against 9, GATA6 36 against 8). 90 % of the expressed genes are within a factor of 2.
- **Endoderm ENCSR559HWG: use; replicate 3 differs from the other two.** All have SOX17, FOXA2, CXCR4, GATA6 and GATA4. Replicate 3 has more CER1 (5,707 against 664 and 606 TPM), GSC (405 against 39 and 37) and NANOG (74 against 6), as at an earlier stage.
- **Heart muscle cells ENCSR379YAE: use; they look like young cells made in culture.** MYH6, MYL7, TNNT2 and NKX2-5 are strong, MYL2 is nearly absent and there are no genes of fibroblasts, vessels or blood. ENCODE names no sex; no gene of chromosome Y is seen. 83 % of the expressed genes are within a factor of 2 between the replicates; replicate 2 has twice the MYL7 and six times the NPPA.
- **Seventeen more hold what their names say, and the sexes fit where ENCODE names one:**
  - cells of vessels, muscle and connective tissue: the inner lining of the aorta ENCSR000CUK (PECAM1, CDH5, VWF; a woman and a man), myoblasts ENCSR444WHQ (MYF5, MYOG, DES, CHRNA1), fibroblasts of the bronchi ENCSR620NSN (COL1A1, DCN, FOXF1, TBX5; the collagen is weaker than in other fibroblasts);
  - blood: activated memory T cells ENCSR538FRP (CD8A, CD8B, GZMB), T helper 2 cells ENCSR588TIV (CD4, GATA3, CCR4);
  - stem cells made from skin, WTC11 ENCSR450EXF (POU5F1, NANOG, LIN28A, SOX2);
  - tumour cells: melanoma A375 ENCSR504VXC (SOX10, S100B, but almost no PMEL), Ewing sarcoma A673 ENCSR558SEE (NR0B1, NKX2-2, CCK, LIPI), rhabdomyosarcoma SJCRH30 ENCSR568YRP (MYOD1, FGFR4, and CDK4 at 6,615 TPM; of chromosome Y RPS4Y1 is there, DDX3Y not), glioblastoma A172 ENCSR580GSX (EGFR; CDKN2A and MTAP silent, no GFAP);
  - tissues: the sphincter between esophagus and stomach ENCSR528ZKN and the muscle layer of the esophagus ENCSR620LQN (DES, MYH11, ACTG2), the pancreas ENCSR586SYA (PRSS1, CELA3A, INS), the brain's prefrontal cortex ENCSR596KAH (SNAP25, SLC17A7, GFAP, MBP), the sciatic nerve ENCSR631NUQ (MPZ, PMP22, SOX10, with much blood), the lining of the esophagus ENCSR636QDK (KRT13, KRT4, CRNN) and the left atrium ENCSR652PHZ (NPPA, MYL7, MYH6).
- **The ascending aorta ENCSR719PXC: use with care, a poor library.** Only 85.9 % of the expressed genes are within a factor of 2 of ENCODE. 97 % of its reads are copies, 15,400 genes are found (20,129 in the thoracic aorta ENCSR429EWK), and the RNA is badly broken (transcript integrity 50, against 70 to 76 in three other tissues of the same project); that this lowers the agreement is likely, not proven. `check_run.py` said "use" and says "with care" since `7e42c09`, for a transcript integrity below 55. ENCODE's description of the sample calls it a piece of vagina, but the reads are of an aorta: ACTA2 4,656 TPM among the protein coding genes, MYH11 666, ELN 402, and none of KRT13, TP63 and HOXA13, which the vagina of the same woman, ENCSR146LBD, has. It holds much blood (HBB 1,119).
- **Precursors of the pancreas made from the stem cells H9 ENCSR733JBX: use; some cells already make hormones.** PDX1, NKX6-1, PTF1A, SOX9 and ONECUT1 fit, POU5F1 is gone (1 and 0 TPM), INS (111 and 99) and GCG (161 and 121) have begun.
- **Nucleoli of GM12878 ENCSR000CVT: use.** The genes of B cells are there (MS4A1, CD79A, PAX5, EBF1), and XIST is very strong (2,793 and 2,471 TPM), as expected for a part of the nucleus of female cells. Only 1 % of the reads are ribosomal RNA. 98 % of the expressed genes are within a factor of 2 between the replicates, called 3 and 4 at ENCODE.
- **Seven more hold what their names say, and nothing speaks against the sexes:** the embryonic stem cells H9 ENCSR712BRU (POU5F1, NANOG, LIN28A, SOX2), T helper 1 cells ENCSR743TJZ (CD4, TBX21, IFNG, CXCR3), the lung cancer cells PC-9 ENCSR743GKS (EGFR, KRT7, EPCAM; NKX2-1 is silent and no gene of chromosome Y or XIST is seen, ENCODE names no sex), the lungs ENCSR718RTN and ENCSR816HLU (SFTPC, SFTPB, NAPSA, AGER), the fat of the belly ENCSR729CAZ (ADIPOQ, PLIN1, LEP, and WT1 and MSLN of the skin around it) and the left colon ENCSR759TPN (CA1, MUC2, KRT20, CDX2, and hardly any muscle, DES 16 TPM). The replicates have 95 to 98 % of the expressed genes within a factor of 2.
- **Rhabdoid tumour cells G401 ENCSR653DFZ: use; many reads fit nowhere.** 33 and 18 % of the trimmed reads have no place in the human genome; they are largely bacteria: of 60 taken at random from each replicate, NCBI's BLAST places 37 and 42 in bacteria, most of them near *Xenophilus aerolatus* (15 and 17) or in the family of Bosea (11 and 11). None is mycoplasma. The others with a hit are the added RNA standards (ERCC), phiX174 and one human read; 18 and 15 have no hit. They do not reach the tracks. The cells are right: SMARCB1, the gene they lack, has 0.0 TPM in both. 82 % of the expressed genes are within a factor of 2 between the replicates, 81 % at ENCODE. 93.0 and 94.4 % agree with ENCODE.
- **Chondrocytes made from the stem cells H9 ENCSR774MGO: use with care; they are hardly cartilage yet, and replicate 1 differs.** The main gene of cartilage, COL2A1, has 1, 26 and 34 TPM among the protein coding genes, ACAN 16, 124 and 118, and COL9A1 none, while COL1A1, a gene of connective tissue, has about 30,000. ENCODE's tables show the same. `check_run.py` says "use", it has no genes for cartilage. Replicates 2 and 3 are nearly the same (98 % of the expressed genes within a factor of 2), replicate 1 agrees with them in only 84 and 85 %, at ENCODE in 85 and 86 %. It lacks genes of stressed cells that the other two have (DDIT3 9 against 77 TPM, also TRIB3, CHAC1 and ATF3). Use replicates 2 and 3 together and replicate 1 alone.
- **Transverse colon ENCSR800WIY: use with care.** 41 % of the reads are ribosomal RNA, and only 10 % by TPM is from protein coding genes; scale the tracks by the genes that are not small RNA. The tissue is right: CA1 2,535 TPM among the protein coding genes, KRT20 712, MUC2 341, CDX2 131, with muscle (DES 731). 95.0 % of the expressed genes agree with ENCODE.
- **Keratinocytes of the hair follicle ENCSR680USE: use, but no small differences between the replicates, which are of two men.** 83 % of the expressed genes are within a factor of 2 between them, 83 % at ENCODE too, and it is largely the same genes that differ (r 0.89): FN1 and MMP9 are ten times higher in replicate 1. Both have KRT14, KRT5, KRT17 and TP63.
- **Glioblastoma cells M059J ENCSR696SMK: use.** PRKDC, the gene this line is known to lack, has 3 and 4 TPM, against 80 and 55 in the glioblastoma A172 ENCSR580GSX. 81 % of the expressed genes are within a factor of 2 between the replicates, 83 % at ENCODE.
- **Seven more hold what their names say:** the neural crest cells made from H9 ENCSR761SHI (SOX10, NGFR, FOXD3, PAX3, no POU5F1), the breast cells MCF 10A ENCSR815NTL (KRT5, KRT14, KRT17; CDKN2A and MTAP silent), the lung cancer cells Calu3 ENCSR897JEH (ERBB2 1,924 and 1,834 TPM, EPCAM, CFTR; no gene of chromosome Y is seen although the donor was a man, so the cells have probably lost it), the leg muscle of a fetus ENCSR699YJR (TNNT3, CKM, ACTA1), the wall between the heart's chambers ENCSR818DBU (MYH7, MYL2, NPPA), T helper 17 cells ENCSR831GLL (CD4, RORC, CCR6; hardly any IL17A, 0.2 TPM) and the fat of the mesentery ENCSR838XNO (ADIPOQ, PLIN1, LEP, FABP4). Of the cells made from H9, a female line, neither ENCSR761SHI nor ENCSR774MGO has XIST; stem cells often lose it in culture. Nothing else speaks against the sexes. The replicates of the first three have 94 to 98 % of the expressed genes within a factor of 2.
- **Kidney tumour cells Caki-2 ENCSR584JXD: use with care, nearly half of the reads are lost.** 47 and 44 % of the trimmed reads have no place in the human genome. They are largely bacteria: of 60 taken at random from each replicate, NCBI's BLAST places 36 and 36 there, most of them near *Xenophilus aerolatus* (10 and 17), Bosea (11 and 8) and Variovorax (9 and 6), the same groups as in G401 ENCSR653DFZ of the same laboratory; 20 and 22 have no hit and none is mycoplasma. These reads do not reach the tracks. The cells fit: PAX8, CDH16, KRT8 and VIM, and genes of chromosome Y as in a man. 76 % of the expressed genes are within a factor of 2 between the replicates, 75 % at ENCODE, so make nothing of small differences between them. 92.5 and 93.2 % agree with ENCODE.
- **Muscle of the calf ENCSR853BNH: use with care.** 33 % of the reads are ribosomal RNA, probably mostly from the mitochondria, whose two ribosomal genes have 44 % of all TPM. The tissue is right (ACTA1 33,143 TPM among the protein coding genes, CKM 37,081, MYH7 4,049, MYH2 6,049) and hardly holds fat or blood. 92.6 % of the expressed genes agree with ENCODE, one of the lower values.
- **Endothelial cells of the kidney's glomeruli ENCSR878EUT: use, but not ENCODE's sex, age and donor for replicate 1.** ENCODE names a boy for it and a girl for replicate 2; the reads of both are female (XIST 12.5 and 23.7 TPM, RPS4Y1 0.0 in both). The RAMPAGE ENCSR469ZUS of the sample of replicate 1 is female too, so ENCODE's record of that sample is wrong and not this library, see [VALIDATION.md](VALIDATION.md). Whether both replicates are of the same girl was not looked up. Both are of endothelium (PECAM1, CDH5, VWF, EHD3); LYVE1 has 791 and 311 TPM among the protein coding genes, COL1A1 142 and 846, so replicate 2 probably also holds some connective tissue. 81 % of the expressed genes are within a factor of 2 between the replicates, 81 % at ENCODE.
- **CD8 memory T cells ENCSR989IFF: use, but as cells that are active.** ENCODE's name says nothing of a treatment, yet the genes of activated and dividing T cells are high: IL2RA 634 TPM among the protein coding genes, IFNG 364, GZMB 2,453, MKI67 85. The naive CD8 cells of the same man, ENCSR957WSE, which were activated on purpose, have 99, 1, 174 and 159.
- **Hepatocytes made from the stem cells H9 ENCSR908ZAS: use, but as young liver cells.** ALB (22,963 and 24,756 TPM among the protein coding genes), APOA1 and SERPINA1 are high, but so is AFP (23,130 and 22,024), a gene of the liver before birth, and CYP3A4 has only 26 and 43.
- **Nine more hold what their names say, and nothing speaks against the sexes:** the fibroblasts GM23248 ENCSR797BPP (COL1A1, DCN), endothelial cells of the breast's small vessels ENCSR815UVL (PECAM1, VWF, CDH5), cells of the small airways ENCSR822SUG (KRT5, KRT14, TP63, a little NKX2-1; ENCODE names no sex, the reads are female), the bone tumour cells SJSA1 ENCSR880EGO (MDM2 2,550 and 2,853, CDK4 4,911 and 4,528), muscle fibres made from LHCN-M2 ENCSR894WMQ (MYOG, MYH3, DES, ACTC1), activated CD4 T cells ENCSR899IVV (CD4, IL2RA, MKI67), naive CD4 T cells ENCSR956ZVR (CCR7, LEF1, SELL, no IL2RA and no MKI67), activated naive CD8 T cells ENCSR957WSE (CD8A, GZMB, MKI67) and activated T helper 17 cells ENCSR964JRR (RORC, CCR6, IL17F 270, IL17A 38). The replicates of the first five have 84 to 94 % of the expressed genes within a factor of 2.
- **"Epithelial cells of the lung's alveoli" ENCSR897KTO: use with care, as fibroblasts of the lung and each replicate alone.** `check_run.py` says "do not use", because they are not what the name says. COL1A1 has 2,124 and 2,869 TPM among the protein coding genes, COL3A1 2,284 and 1,699, VIM 3,812 and 4,369, while EPCAM has 1 and 3, SFTPC 0 in both, and NKX2-1 0 and 1; ENCODE's tables show the same. TBX5 (89 and 11), FOXF1 (88 and 48) and TBX4 (62 and 2) point to the lung, in replicate 2 more weakly. The RAMPAGE ENCSR376IXU is of the same two samples and says the same, see [VALIDATION.md](VALIDATION.md). The two are of different people and differ much: 66 % of the expressed genes are within a factor of 2 between them, 65 % at ENCODE. Replicate 1 is female, as named; replicate 2 is male, ENCODE names no sex.
- **The induced stem cells GM23338 ENCSR938LSP and the nerve cells made from them, ENCSR968WKR: use.** The first have POU5F1, NANOG, LIN28A and SOX2, and no PAX6. The second have TUBB3 (5,391 and 5,605 TPM among the protein coding genes), STMN2, SNAP25 and SYT1, but POU5F1 is still at 90 and 109, against about 1,700 in the stem cells, so some of these are probably left. "Bipolar" describes their shape: the genes of the retina's bipolar cells, GRM6 and VSX2, are silent, and PRPH, ISL1 and POU4F1 point to nerve cells of the periphery. All are male, as named. The replicates have 90 and 91 % of the expressed genes within a factor of 2.
- **Three more lines hold what their names say, and nothing speaks against the sexes:** the fibroblasts of the foreskin HFFc6 ENCSR841QAC (COL1A1, TWIST2), the brain tumour cells H4 ENCSR919QJT (VIM, CD44; CDKN2A and MTAP silent, no GFAP) and the colon tumour cells HT-29 ENCSR971GPJ (VIL1, EPCAM, KRT20). Of HFFc6, replicates 2 and 3 have 97 % of the expressed genes within a factor of 2, replicate 1 agrees with them in 91 and 93 %, at ENCODE too; of H4 it is 88 %, of HT-29 92 %. In replicate 1 of H4 38 % of the trimmed reads fit nowhere in the human genome, in replicate 2 14 %. Those of replicate 1 are largely bacteria, as in G401 and Caki-2 of the same laboratory: of 60 taken at random, NCBI's BLAST places 34 there, most of them near Bosea (10), *Xenophilus aerolatus* (9) and Variovorax (6); 25 have no hit and none is mycoplasma. They do not reach the tracks.
- **The bone tumour cells MG63 ENCSR971KNW, the last of the list: use, but better each replicate alone.** 72 % of the expressed genes are within a factor of 2 between our two replicates, 71 % between ENCODE's two, and it is largely the same genes that differ (r 0.78). Replicate 2 has a second difference that TPM shows: half of its TPM is the small RNA of the signal recognition particle (RN7SL1, RN7SL2), in replicate 1 5 %; compare them among the protein coding genes only. COL1A1, COL1A2, LOX and TNFRSF11B are strong, CDKN2A is silent, and the reads are male, as ENCODE says. The bone genes RUNX2, IBSP and BGLAP are nearly absent, at ENCODE too (RUNX2).
- **The strands are as ENCODE says in all 232.** ENCODE names a strand for every one of the 232 experiments that can be made, none is called unstranded.
- **Kidney ENCSR071ZMO:** ENCODE's table was made from only one of its two sequencing runs, 28.5 of 42.6 million pairs, so our counts are higher.
- **Mesodermal cells ENCSR500UOD:** only 46 % of the raw reads have one place, and 46 % of the trimmed ones have several. The genes agree with ENCODE all the same. Which repeats these are was not looked up.
- **Pancreas ENCSR629VMZ: use, although only 48 % of the raw reads have one place.** 46 % of the trimmed ones have several. The strongest gene is RN7SL2, a small RNA of the cell with many copies in the genome; together with RN7SL1 it has 18 % of all TPM, which can explain much of this (the reads themselves were not looked up). The genes of the pancreas are strong (INS, REG1A, PRSS1, CELA3A), and 96.6 % of the expressed genes agree with ENCODE.
- **The fat ENCSR686JJB also holds stomach; do not use it as fat.** `check_run.py` finds 8 of 8 stomach genes, at 23 % of their level in the stomach. GKN1 has 1,578 TPM, LIPF 1,518 and PGC 746; in the heart ENCSR675YAS and the spleen ENCSR910QOX they have 0.3 or less. The genes of fat are strong too (ADIPOQ 647, PLIN1 933). ENCODE's own table shows the same (GKN1 1,435, LIPF 1,715, PGC 863), so the stomach is in the reads and not from our steps. ENCODE has no warning for this experiment. Whether the two tissues were cut together or the libraries were mixed later is not known.
- **NCI-H460, ENCSR625QJI: use; replicate 1 is a little lower, 92.9 %.** Among the strongest genes that differ are short ones, such as RPL37: we count 10,233 fragments and ENCODE 9,590, but the TPM are 3,631 and 164. So for such genes the counts agree and the length used for the TPM does not. Over all genes the counts have a rank correlation of 0.99. Of the reads 94 and 89 % are copies.
- **Aorta ENCSR995BHD: use, although only 46 % of the raw reads have one place.** 43 % of the trimmed ones have several, and 94 % are copies. The small RNA of the pancreas is not the cause here (RN7SL genes have 0.2 % of all TPM); which repeats these are was not looked up. 96.5 % of the expressed genes agree with ENCODE.
- **HUES64, ENCSR738PHQ: use with care.** Only 33 % of the raw reads have one place, 60 % of the trimmed ones have several and 16 % are ribosomal; the 5.8S ribosomal RNA has the highest TPM of all genes. So much of the library is ribosomal RNA that was not removed. The other genes agree with ENCODE, 97.5 % within a factor of 2.
- **BLaER1, ENCSR995VZR: use with care; its two replicates differ, and they do so at ENCODE as well.** 54 % of the expressed genes are within a factor of 2 between our two replicates and also between ENCODE's two, rank correlation 0.89 in both. So it is the libraries, not our run. They hold RNA of the nucleus, 9 hours after a treatment. Replicate 1 has more of its reads in introns, 31 against 17 %, and more small RNA. CEBPA is three times higher in replicate 2, so the treatment may have gone further there; that is a guess.
- **Left out: 19 experiments, all of one laboratory (Costello, UCSF), since ENCODE has no released reads for them:** ENCSR148SUU, ENCSR176FKY, ENCSR192NBO, ENCSR224HFZ, ENCSR249CKG, ENCSR256YHI, ENCSR261ISO, ENCSR271DJJ, ENCSR282KJZ, ENCSR409JSP, ENCSR433YBD, ENCSR470JHE, ENCSR534UXT, ENCSR634LOX, ENCSR672JUF, ENCSR714QAF, ENCSR967BBU, ENCSR969JYY and ENCSR999CPT.
- **Speed: about 85 million fragments an hour with 8 cores,** 45 to 161 in the single runs.

## 2026-12-27 — PRO-cap for KronGenome, all 215 experiments: the starts lie on ENCODE's bases; the neck muscle ENCSR964OON is lung, and its reads are mixed into the sciatic nerve ENCSR794VAJ, which was run again without them; five samples named as women's are of men; the astrocytes ENCSR516KII have none of the usual genes of astrocytes; the "breast carcinoma" ENCSR813CRU looks like a tumour of the ovary; the cerebral cortex and the spinal cord are nearly empty, the omental fat and one replicate of K562 are weak, and HCT116 cells treated to remove RAD21, MED14 or SMARCA5 have few ends near known starts

<a id="procap-krongenome"></a>
`ends` at `57c1536`, 8 cores and 64 GB, from the same shared list. From 28 December, 11:37, experiments that begin run at `fa77410`, which leaves out the pairs without RNA before the alignment; their last column says so. From 15:25 on they run at `6a19280`, where a start just before a variant counts at its real base, 1 to 4 % more starts in four samples; see [VALIDATION.md](VALIDATION.md). The 83 runs of the first two commits have been counted again from their alignments (job arrays 7063374 and 7063509, 30 December), so all 215 now have this version, and the table shows its numbers. The 101 libraries have 0.5 to 3.8 % more starts. In 24 of them the share of copies is 1 to 3 points higher, since reads whose start was unclear before are now counted or known as copies. The verdict stayed the same in all 83. Numbers in the notes below may still be of the older count. Between the first two commits the counts and tracks stay the same (tested on ENCSR179FHG), but the share of read pairs with one place cannot be compared between the two commits. Correlation over all bases of chromosome 1 with a count in one of the two, plus and minus strand, beside ENCODE's tracks of unique reads of 2025:

| Experiment | Raw read pairs | Starts counted | Copies by the barcode | Near known starts | On the right strand | Agrees with ENCODE | Highest when moved by 1 or 2 bases | Our starts for 100 of ENCODE's | Time |
|---|---|---|---|---|---|---|---|---|---|
| ENCSR657RPS, uterus | 76.5 M | 29.1 M | 20.4 % | 59.2 % | 89.0 % | 0.94, 0.98 | 0.23 | 98, of both sets | 17 min |
| ENCSR122BHP, lymph node of the colon | 86.5 M | 32.8 M | 20.4 % | 58.6 % | 87.8 % | 0.97, 0.97 | 0.25 | 100, of both sets | 26 min |
| ENCSR347PQY, upper lobe of the left lung | 103.2 M | 17.6 M | 66.6 % | 58.3 % | 89.1 % | 0.97, 0.97 | 0.13 | 85, of both sets | 31 min |
| ENCSR472ETC, fallopian tube | 96.1 M | 46.9 M | 31.6 % | 56.1 % | 87.6 % | 0.96, 0.98 | 0.20 | 99, of both sets | 26 min |
| ENCSR926PFT, omental fat pad | 24.5 M | **0.7 M** | **93.9 %** | 60.0 % | 90.3 % | 0.95, 0.99 | 0.18 | 97 | 8 min |
| ENCSR124RWD, right ventricle myocardium | 119.2 M | 32.6 M | 43.3 % | 57.0 % | 86.0 % | 0.94, 0.97 | 0.24 | 100, of both sets | 31 min |
| ENCSR359PWL, H9, replicate 1 | 71.7 M | 28.9 M | 47.9 % | 51.1 % | 88.2 % | 0.92, 0.98 | 0.34 | 97 | 36 min for both |
| ENCSR359PWL, H9, replicate 2 | 58.7 M | 27.2 M | 41.8 % | 50.1 % | 88.2 % | 0.93, 0.98 | 0.31 | 97 | 36 min for both |
| ENCSR261KBX, K562, replicate 1 | 4.7 M | 2.7 M | no barcode | 22.4 % | 87.2 % | 0.97, 0.97 | 0.12 | 95 | 7 min for both |
| ENCSR261KBX, K562, replicate 2 | 24.0 M | 18.1 M | no barcode | 48.9 % | 85.4 % | 0.97, 0.97 | 0.16 | 96 | 7 min for both |
| ENCSR604EBH, K562, replicate 1 | 3.0 M | 1.5 M | no barcode | 22.5 % | 87.5 % | 0.98, 0.96 | 0.10 | 96 | 6 min for both |
| ENCSR604EBH, K562, replicate 2 | 18.0 M | 14.1 M | no barcode | 48.8 % | 85.6 % | 0.95, 0.96 | 0.17 | 96, of both sets | 6 min for both |
| ENCSR219NJB, spleen | 149.2 M | 59.4 M | 39.5 % | 58.4 % | 86.8 % | 0.95, 0.97 | 0.33 | 102 | 44 min |
| ENCSR015HKC, uterus | 78.9 M | 43.2 M | 22.9 % | 64.4 % | 87.9 % | 0.92, 0.98 | 0.27 | 101, of both sets | 24 min |
| ENCSR089CQL, T-cell | 42.9 M | 27.3 M | 21.4 % | 63.5 % | 89.9 % | 0.90, 0.97 | 0.43 | 102 | 14 min |
| ENCSR118KGX, T-cell | 39.0 M | 18.5 M | 37.3 % | 61.5 % | 88.3 % | 0.91, 0.97 | 0.46 | 100 | 14 min |
| ENCSR675RBN, cerebral cortex | 111.5 M | 0.2 M | 76.3 % | 49.0 % | 88.2 % | 0.82, 0.90 | -0.06 | 97, of both sets | 53 min |
| ENCSR065NDB, T-cell | 49.4 M | 30.8 M | 23.4 % | 63.7 % | 88.7 % | 0.90, 0.97 | 0.45 | 101 | 16 min |
| ENCSR104MSL, pancreas | 85.2 M | 17.3 M | 24.4 % | 46.4 % | 85.8 % | 0.97, 0.97 | 0.14 | 95, of both sets | 15 min |
| ENCSR074XYR, Colon Carcinoma Metastatic in the Brain | 53.6 M | 15.0 M | 21.3 % | 52.0 % | 86.5 % | 0.92, 0.99 | 0.19 | 99 | 12 min |
| ENCSR149WMX, Metastatic Liver Carcinoma in the Lung | 41.0 M | 21.3 M | 16.4 % | 57.3 % | 88.0 % | 0.93, 0.98 | 0.40 | 101 | 13 min |
| ENCSR353JON, spinal cord | 13.8 M | 0.3 M | 91.8 % | 55.0 % | 88.6 % | 0.96, 0.98 | 0.05 | 101 | 6 min |
| ENCSR062QYF, cerebellum | 86.0 M | 50.2 M | 22.5 % | 63.3 % | 86.1 % | 0.90, 0.98 | 0.19 | 100, of both sets | 25 min |
| ENCSR074XOP, HCT116, replicate 1 | 43.2 M | 27.4 M | 15.7 % | 55.7 % | 85.8 % | 0.94, 0.94 | 0.26 | 95, of each of 2 sets | 32 min for both |
| ENCSR074XOP, HCT116, replicate 2 | 41.2 M | 24.9 M | 15.2 % | 55.6 % | 85.7 % | 0.94, 0.95 | 0.28 | 96, of each of 2 sets | 32 min for both |
| ENCSR100EDZ, HCT116, replicate 1 | 32.6 M | 17.9 M | 14.5 % | 29.7 % | 82.5 % | 0.79, 0.96 | 0.20 | 96, of each of 2 sets | 18 min for both |
| ENCSR100EDZ, HCT116, replicate 2 | 40.9 M | 19.0 M | 16.4 % | 31.4 % | 82.7 % | 0.89, 0.94 | 0.19 | 95, of each of 2 sets | 18 min for both |
| ENCSR175VMO, Metastatic Pancreatic Carcinoma in the Ovary | 55.0 M | 19.7 M | 14.2 % | 58.4 % | 88.9 % | 0.91, 0.97 | 0.17 | 101 | 13 min |
| ENCSR197JLW, HCT116, replicate 1 | 13.1 M | 9.1 M | 7.9 % | 49.2 % | 86.2 % | 0.95, 0.94 | 0.32 | 95, of each of 2 sets | 15 min for both |
| ENCSR197JLW, HCT116, replicate 2 | 39.7 M | 17.1 M | 21.2 % | 49.0 % | 86.2 % | 0.94, 0.97 | 0.30 | 96, of each of 2 sets | 15 min for both |
| ENCSR300AAD, Metastatic Liver Carcinoma in the Adrenal Gland | 34.4 M | 12.4 M | 24.3 % | 55.4 % | 89.4 % | 0.94, 0.98 | 0.20 | 101 | 12 min |
| ENCSR219IHS, A549, replicate 1 | 33.0 M | 4.2 M | 55.6 % | 48.9 % | 84.8 % | 0.78, 0.69 | 0.50 | 95 | 16 min for both |
| ENCSR219IHS, A549, replicate 2 | 34.5 M | 6.0 M | 60.0 % | 47.7 % | 85.5 % | 0.80, 0.71 | 0.51 | 98 | 16 min for both |
| ENCSR220XSM, K562 | 124.5 M | 48.6 M | 22.9 % | 58.5 % | 86.6 % | 0.96, 0.97 | 0.27 | 98, of both sets | 41 min |
| ENCSR644TYW, Colon Carcinoma Metastatic in the Brain | 33.9 M | 9.6 M | 20.5 % | 56.5 % | 87.7 % | 0.96, 0.99 | 0.29 | 99 | 8 min |
| ENCSR008TSD, Metastatic Breast Carcinoma in the Brain | 102.3 M | 36.6 M | 30.9 % | 58.3 % | 87.8 % | 0.98, 0.99 | 0.19 | 99, of both sets | 26 min |
| ENCSR165QKR, HCT116, replicate 1 | 43.5 M | 25.1 M | 15.4 % | 55.8 % | 86.3 % | 0.93, 0.94 | 0.28 | 94, of each of 2 sets | 26 min for both |
| ENCSR165QKR, HCT116, replicate 2 | 38.6 M | 24.5 M | 15.0 % | 53.4 % | 86.0 % | 0.93, 0.94 | 0.33 | 95, of each of 2 sets | 26 min for both |
| ENCSR374OGG, pancreas | 144.7 M | 35.1 M | 33.1 % | 51.2 % | 87.1 % | 0.97, 0.97 | 0.20 | 99, of both sets | 32 min |
| ENCSR489BCG, pancreas | 127.9 M | 36.7 M | 31.5 % | 59.5 % | 88.6 % | 0.97, 0.98 | 0.15 | 101 | 30 min |
| ENCSR666GXV, Colon Carcinoma Metastatic in the Lung | 44.9 M | 20.4 M | 13.6 % | 62.4 % | 87.8 % | 0.96, 0.97 | 0.27 | 101 | 13 min |
| ENCSR235BZZ, gastrocnemius medialis | 79.0 M | 30.7 M | 33.4 % | 59.9 % | 88.6 % | 0.96, 0.98 | 0.19 | 101, of both sets | 25 min |
| ENCSR520PUD, HEK293 | 149.0 M | 58.5 M | 27.5 % | 57.1 % | 87.3 % | 0.94, 0.97 | 0.34 | 98, of both sets | 38 min |
| ENCSR701MOE, T-cell | 35.3 M | 19.9 M | 31.1 % | 62.6 % | 90.1 % | 0.91, 0.97 | 0.43 | 101 | 16 min |
| ENCSR023NXW, right common carotid artery plus branches | 121.3 M | 50.7 M | 27.2 % | 64.2 % | 89.1 % | 0.95, 0.98 | 0.21 | 100, of both sets | 34 min |
| ENCSR045XAW, urinary bladder | 123.9 M | 29.0 M | 33.1 % | 57.5 % | 88.3 % | 0.97, 0.97 | 0.14 | 99, of both sets | 28 min |
| ENCSR065QHA, left lobe of liver | 94.5 M | 33.5 M | 28.6 % | 53.6 % | 90.3 % | 0.95, 0.98 | 0.19 | 100, of both sets | 25 min |
| ENCSR744JVA, pancreas | 208.0 M | 38.8 M | 54.6 % | 52.2 % | 87.4 % | 0.96, 0.98 | 0.17 | 99, of both sets | 44 min |
| ENCSR053UMZ, cerebellum | 112.6 M | 11.0 M | 84.2 % | 54.4 % | 85.2 % | 0.97, 0.79 | 0.16 | 95 | 36 min |
| ENCSR069DQH, cytotoxic T cell | 108.0 M | 44.4 M | 47.0 % | 53.1 % | 89.6 % | 0.88, 0.97 | 0.44 | 101, of both sets | 40 min |
| ENCSR072JHG, liver | 104.4 M | 34.0 M | 24.9 % | 51.4 % | 89.6 % | 0.97, 0.98 | 0.17 | 102, of both sets | 25 min |
| ENCSR077MAX, tibial nerve | 239.4 M | 21.7 M | 82.2 % | 64.1 % | 88.6 % | 0.97, 0.98 | 0.20 | 102, of both sets | 84 min |
| ENCSR083AMN, B cell | 124.0 M | 53.3 M | 46.8 % | 60.4 % | 88.8 % | 0.92, 0.97 | 0.43 | 101, of both sets | 46 min |
| ENCSR087CGY, ovary | 100.4 M | 45.6 M | 27.0 % | 67.7 % | 87.2 % | 0.97, 0.98 | 0.18 | 101, of both sets | 28 min |
| ENCSR093JST, monocyte | 198.8 M | 31.0 M | 63.2 % | 45.8 % | 91.0 % | 0.96, 0.98 | 0.28 | 100, of both sets | 49 min |
| ENCSR098LLB, endothelial cell of umbilical vein | 123.7 M | 32.9 M | 33.5 % | 51.4 % | 86.6 % | 0.97, 0.98 | 0.23 | 48, of all 3 sets | 26 min |
| ENCSR100PNA, paraaortic lymph node | 118.7 M | 33.4 M | 30.4 % | 60.5 % | 89.1 % | 0.95, 0.96 | 0.14 | 100, of both sets | 27 min |
| ENCSR117JKC, trachea | 129.5 M | 29.3 M | 47.5 % | 62.4 % | 89.6 % | 0.97, 0.97 | 0.18 | 101, of both sets | 36 min |
| ENCSR124AWE, SUDHL5, replicate 1 | 34.7 M | 8.8 M | 70.0 % | 49.7 % | 89.8 % | 0.91, 0.98 | 0.29 | 98 | 29 min for both |
| ENCSR124AWE, SUDHL5, replicate 2 | 57.5 M | 10.4 M | 78.4 % | 50.6 % | 89.8 % | 0.92, 0.98 | 0.26 | 97 | 29 min for both |
| ENCSR153AON, esophagus squamous epithelium | 110.8 M | 47.9 M | 23.9 % | 56.0 % | 88.9 % | 0.96, 0.98 | 0.23 | 100, of both sets | 32 min |
| ENCSR212GWU, breast | 83.7 M | 16.9 M | 53.2 % | 62.8 % | 86.0 % | 0.96, 0.99 | 0.24 | 100, of both sets | 27 min |
| ENCSR720EXP, Metastatic Liver Carcinoma in the Lung | 37.9 M | 13.7 M | 22.7 % | 59.4 % | 88.1 % | 0.94, 0.98 | 0.37 | 100 | 10 min |
| ENCSR179FHG, sigmoid colon | 101.4 M | 7.2 M | 73.7 % | 57.0 % | 89.2 % | 0.97, 0.97 | 0.21 | 105, of both sets | 34 min |
| ENCSR180NBV, Metastatic Breast Carcinoma in the Brain | 94.6 M | 11.2 M | 71.9 % | 62.1 % | 88.6 % | 0.95, 0.99 | 0.31 | 101, of both sets | 25 min |
| ENCSR261OWE, HCT116, replicate 1 | 31.1 M | 18.9 M | 14.0 % | 53.8 % | 86.1 % | 0.92, 0.94 | 0.31 | 95, of each of 2 sets | 22 min for both |
| ENCSR261OWE, HCT116, replicate 2 | 36.7 M | 18.4 M | 18.9 % | 56.1 % | 86.4 % | 0.93, 0.97 | 0.33 | 96, of each of 2 sets | 22 min for both |
| ENCSR273ORE, HCT116, replicate 1 | 34.2 M | 14.3 M | 17.4 % | 56.3 % | 85.4 % | 0.91, 0.95 | 0.31 | 96, of each of 2 sets | 20 min for both |
| ENCSR273ORE, HCT116, replicate 2 | 39.4 M | 13.2 M | 18.1 % | 56.5 % | 85.3 % | 0.92, 0.95 | 0.28 | 96, of each of 2 sets | 20 min for both |
| ENCSR331QXJ, Colon Carcinoma Metastatic in the Lung | 51.6 M | 14.1 M | 18.7 % | 56.3 % | 88.0 % | 0.93, 0.97 | 0.21 | 101 | 13 min |
| ENCSR155NVW, penis | 147.7 M | 25.2 M | 61.5 % | 56.1 % | 88.1 % | 0.96, 0.98 | 0.25 | 100, of both sets | 52 min |
| ENCSR216FUJ, Metastatic Breast Carcinoma in the Brain | 136.2 M | 33.7 M | 50.2 % | 62.1 % | 88.9 % | 0.90, 0.99 | 0.66 | 101, of both sets | 34 min |
| ENCSR219QKX, heart right ventricle | 106.4 M | 26.1 M | 42.1 % | 57.7 % | 86.4 % | 0.95, 0.98 | 0.23 | 99, of both sets | 28 min |
| ENCSR335ZMZ, OCI-LY7, replicate 1 | 43.0 M | 19.3 M | 17.5 % | 55.2 % | 86.5 % | 0.94, 0.97 | 0.35 | 96 | 18 min for both |
| ENCSR335ZMZ, OCI-LY7, replicate 2 | 28.1 M | 0.9 M | 85.9 % | 48.8 % | 86.8 % | 0.94, 0.96 | 0.24 | 107 | 18 min for both |
| ENCSR617JRP, Metastatic Breast Carcinoma in the Ovary | 55.1 M | 22.0 M | 22.4 % | 53.8 % | 87.2 % | 0.95, 0.97 | 0.25 | 98, of both sets | 16 min |
| ENCSR673CJC, Metastatic Lung Carcinoma in the Adrenal Gland | 48.6 M | 19.3 M | 15.3 % | 59.5 % | 87.4 % | 0.95, 0.98 | 0.22 | 100 | 12 min |
| ENCSR723NVI, T-cell | 41.7 M | 21.7 M | 33.3 % | 60.7 % | 88.7 % | 0.90, 0.97 | 0.40 | 101 | 18 min |
| ENCSR215OJB, GM23338, replicate 1 | 96.0 M | 41.3 M | 41.2 % | 43.4 % | 86.6 % | 0.93, 0.97 | 0.31 | 94, of both sets | 67 min for both |
| ENCSR215OJB, GM23338, replicate 2 | 82.5 M | 27.1 M | 50.2 % | 48.5 % | 87.5 % | 0.91, 0.98 | 0.43 | 95, of both sets | 67 min for both |
| ENCSR216UNW, lower lobe of left lung | 178.9 M | 43.9 M | 51.8 % | 49.5 % | 86.3 % | 0.97, 0.97 | 0.21 | 100, of both sets | 57 min |
| ENCSR220OLX, left colon | 97.0 M | 29.9 M | 35.9 % | 50.8 % | 88.7 % | 0.98, 0.98 | 0.16 | 99, of both sets | 28 min |
| ENCSR222JNI, endothelial cell, replicate 1 | 52.0 M | 27.6 M | 34.3 % | 45.8 % | 86.5 % | 0.94, 0.98 | 0.30 | 97 | 30 min for both |
| ENCSR222JNI, endothelial cell, replicate 2 | 49.8 M | 26.3 M | 36.4 % | 46.1 % | 86.4 % | 0.93, 0.98 | 0.33 | 97 | 30 min for both |
| ENCSR393PGX, breast epithelium | 64.4 M | 15.3 M | 67.9 % | 65.8 % | 87.7 % | 0.99, 0.99 | 0.17 | 100 | 22 min, at `fa77410` |
| ENCSR229XTQ, skeletal muscle tissue | 141.3 M | 8.1 M | 62.5 % | 58.4 % | 87.7 % | 0.95, 0.98 | 0.19 | 99, of both sets | 53 min |
| ENCSR233GRN, bronchus | 113.7 M | 39.0 M | 18.6 % | 58.5 % | 87.3 % | 0.97, 0.98 | 0.26 | 98, of both sets | 27 min, at `fa77410` |
| ENCSR243MVI, liver | 201.4 M | 8.5 M | 91.9 % | 61.8 % | 89.8 % | 0.98, 0.98 | 0.15 | 105 | 57 min, at `fa77410` |
| ENCSR245UIS, Karpas-422, replicate 1 | 35.1 M | 6.5 M | 75.1 % | 51.3 % | 89.6 % | 0.96, 0.96 | 0.20 | 96 | 32 min for both, at `fa77410` |
| ENCSR245UIS, Karpas-422, replicate 2 | 77.8 M | 3.4 M | 91.7 % | 52.1 % | 89.6 % | 0.97, 0.95 | 0.20 | 93 | 32 min for both, at `fa77410` |
| ENCSR245HPE, psoas muscle | 172.5 M | 17.1 M | 82.3 % | 50.8 % | 87.3 % | 0.97, 0.98 | 0.20 | 100, of both sets | 48 min, at `fa77410` |
| ENCSR246YHR, esophagus muscularis mucosa | 101.4 M | 45.6 M | 30.3 % | 62.3 % | 88.6 % | 0.94, 0.98 | 0.23 | 101, of both sets | 27 min, at `fa77410` |
| ENCSR255VLW, jejunum | 101.6 M | 32.5 M | 28.2 % | 60.8 % | 88.2 % | 0.98, 0.98 | 0.19 | 99, of both sets | 23 min, at `fa77410` |
| ENCSR360MUR, HCT116, replicate 1 | 35.3 M | 22.2 M | 14.9 % | 55.6 % | 86.0 % | 0.93, 0.94 | 0.29 | 96, of each of 2 sets | 26 min for both, at `fa77410` |
| ENCSR360MUR, HCT116, replicate 2 | 37.3 M | 22.3 M | 15.1 % | 56.1 % | 86.0 % | 0.92, 0.95 | 0.30 | 96, of each of 2 sets | 26 min for both, at `fa77410` |
| ENCSR273JQN, HCT116, replicate 1 | 54.2 M | 35.1 M | 16.7 % | 53.9 % | 86.3 % | 0.94, 0.94 | 0.27 | 95, of each of 2 sets | 28 min for both, at `fa77410` |
| ENCSR273JQN, HCT116, replicate 2 | 36.1 M | 23.1 M | 14.5 % | 51.6 % | 86.0 % | 0.94, 0.95 | 0.29 | 95, of each of 2 sets | 28 min for both, at `fa77410` |
| ENCSR718AQM, HCT116, replicate 1 | 26.9 M | 7.5 M | 24.6 % | 32.3 % | 85.4 % | 0.48, 0.94 | 0.26 | 93 | 24 min for both, at `fa77410` |
| ENCSR718AQM, HCT116, replicate 2 | 36.7 M | 9.4 M | 34.9 % | 26.6 % | 84.5 % | 0.55, 0.93 | 0.32 | 93 | 24 min for both, at `fa77410` |
| ENCSR753TEA, liver | 44.1 M | 23.5 M | 24.4 % | 64.8 % | 90.3 % | 0.95, 0.98 | 0.17 | 106 | 15 min, at `fa77410` |
| ENCSR876AEQ, Metastatic Liver Carcinoma in the Adrenal Gland | 44.5 M | 16.8 M | 21.0 % | 55.3 % | 88.5 % | 0.95, 0.98 | 0.17 | 102 | 18 min, at `fa77410` |
| ENCSR248SVP, osteocyte, replicate 1 | 107.4 M | 17.1 M | 78.5 % | 57.0 % | 87.2 % | 0.96, 0.99 | 0.22 | 100 | 41 min for both, at `6a19280` |
| ENCSR248SVP, osteocyte, replicate 2 | 56.2 M | 6.0 M | 38.3 % | 57.1 % | 87.4 % | 0.96, 0.99 | 0.22 | 99 | 41 min for both, at `6a19280` |
| ENCSR374RDU, breast | 80.8 M | 21.7 M | 54.3 % | 62.9 % | 87.0 % | 0.95, 0.99 | 0.27 | 100, of both sets | 20 min, at `6a19280` |
| ENCSR250REI, peripheral blood mononuclear cell | 116.2 M | 33.2 M | 58.5 % | 56.7 % | 89.7 % | 0.90, 0.98 | 0.43 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR255MUU, progenitor cell of endocrine pancreas, replicate 1 | 70.1 M | 18.9 M | 65.9 % | 47.5 % | 87.0 % | 0.94, 0.98 | 0.29 | 98 | 37 min for both, at `6a19280` |
| ENCSR255MUU, progenitor cell of endocrine pancreas, replicate 2 | 65.5 M | 10.0 M | 78.8 % | 47.3 % | 86.9 % | 0.93, 0.99 | 0.35 | 99 | 37 min for both, at `6a19280` |
| ENCSR262PWK, type B pancreatic cell, replicate 1 | 95.9 M | 17.8 M | 72.2 % | 47.6 % | 88.4 % | 0.98, 0.99 | 0.23 | 100 | 38 min for both, at `6a19280` |
| ENCSR262PWK, type B pancreatic cell, replicate 2 | 62.0 M | 4.6 M | 80.9 % | 52.5 % | 88.4 % | 0.98, 0.99 | 0.14 | 102 | 38 min for both, at `6a19280` |
| ENCSR266TET, bronchial lymph node | 179.8 M | 50.9 M | 25.9 % | 57.4 % | 88.3 % | 0.95, 0.96 | 0.12 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR269FMG, liver | 132.4 M | 35.2 M | 29.6 % | 56.1 % | 90.5 % | 0.95, 0.98 | 0.17 | 102, of both sets | 27 min, at `6a19280` |
| ENCSR280NVT, vagina | 107.6 M | 47.9 M | 27.6 % | 66.0 % | 88.4 % | 0.97, 0.98 | 0.17 | 102, of both sets | 28 min, at `6a19280` |
| ENCSR282COG, gallbladder | 108.9 M | 32.2 M | 26.6 % | 56.5 % | 88.5 % | 0.96, 0.99 | 0.26 | 100, of both sets | 23 min, at `6a19280` |
| ENCSR270EGA, left cardiac atrium | 153.0 M | 21.2 M | 65.2 % | 58.0 % | 86.6 % | 0.93, 0.96 | 0.18 | 101, of both sets | 31 min, at `6a19280` |
| ENCSR282IJP, neutrophil | 192.8 M | 5.7 M | 92.8 % | 57.6 % | 90.6 % | 0.98, 1.00 | 0.17 | 104, of both sets | 43 min, at `6a19280` |
| ENCSR290MPW, heart left ventricle | 102.7 M | 31.6 M | 47.8 % | 54.5 % | 89.9 % | 0.93, 0.98 | 0.24 | 101, of both sets | 27 min, at `6a19280` |
| ENCSR294JPW, left ventricle myocardium | 100.3 M | 32.0 M | 44.9 % | 56.4 % | 86.3 % | 0.93, 0.97 | 0.25 | 101, of both sets | 25 min, at `6a19280` |
| ENCSR296MTV, left common carotid artery plus branches | 182.3 M | 8.4 M | 85.6 % | 57.4 % | 88.3 % | 0.98, 0.98 | 0.15 | 101, of both sets | 37 min, at `6a19280` |
| ENCSR296XBI, T-cell | 98.9 M | 36.3 M | 42.2 % | 51.5 % | 89.4 % | 0.86, 0.98 | 0.49 | 100, of both sets | 26 min, at `6a19280` |
| ENCSR305RPP, testis | 96.8 M | 33.0 M | 31.9 % | 57.3 % | 85.6 % | 0.96, 0.98 | 0.17 | 100, of both sets | 22 min, at `6a19280` |
| ENCSR321WCE, neural crest cell, replicate 1 | 59.7 M | 18.5 M | 51.6 % | 46.2 % | 87.5 % | 0.93, 0.98 | 0.34 | 98 | 34 min for both, at `6a19280` |
| ENCSR321WCE, neural crest cell, replicate 2 | 60.9 M | 20.2 M | 51.4 % | 45.8 % | 87.2 % | 0.92, 0.98 | 0.37 | 98 | 34 min for both, at `6a19280` |
| ENCSR331UGM, liver | 158.6 M | 56.4 M | 39.6 % | 66.1 % | 90.3 % | 0.98, 0.99 | 0.16 | 104, of both sets | 42 min, at `6a19280` |
| ENCSR338WJS, pancreas | 169.5 M | 37.3 M | 57.9 % | 60.3 % | 89.3 % | 0.97, 0.97 | 0.13 | 103, of both sets | 36 min, at `6a19280` |
| ENCSR342WAR, neuron, replicate 1 | 56.9 M | 23.7 M | 44.0 % | 48.8 % | 85.9 % | 0.90, 0.97 | 0.33 | 98 | 35 min for both, at `6a19280` |
| ENCSR342WAR, neuron, replicate 2 | 55.6 M | 28.4 M | 36.4 % | 47.2 % | 86.1 % | 0.93, 0.97 | 0.26 | 98 | 35 min for both, at `6a19280` |
| ENCSR368ARY, pulmonary artery | 156.2 M | 14.7 M | 77.9 % | 57.6 % | 88.5 % | 0.97, 0.97 | 0.14 | 100, of both sets | 30 min, at `6a19280` |
| ENCSR810UBG, Metastatic Breast Carcinoma in the Ovary | 67.3 M | 29.0 M | 22.8 % | 55.7 % | 86.7 % | 0.94, 0.98 | 0.30 | 101 | 19 min, at `6a19280` |
| ENCSR813CRU, Metastatic Breast Carcinoma in the Brain | 67.8 M | 29.5 M | 24.5 % | 52.3 % | 87.9 % | 0.92, 0.97 | 0.38 | 99, of both sets | 19 min, at `6a19280` |
| ENCSR178XKL, WTC11, replicate 1 | 286.8 M | 8.6 M | 93.1 % | 44.8 % | 87.6 % | 0.87, 0.95 | 0.40 | 86, of both sets | 143 min for both, at `6a19280` |
| ENCSR178XKL, WTC11, replicate 2 | 234.3 M | 18.1 M | 86.4 % | 52.1 % | 88.5 % | 0.85, 0.98 | 0.38 | 96, of both sets | 143 min for both, at `6a19280` |
| ENCSR353ZXW, SP-49, replicate 1 | 70.4 M | 3.1 M | 93.5 % | 59.0 % | 88.1 % | 0.90, 0.99 | 0.24 | 101 | 39 min for both, at `6a19280` |
| ENCSR353ZXW, SP-49, replicate 2 | 103.3 M | 3.7 M | 94.1 % | 59.5 % | 88.2 % | 0.88, 0.99 | 0.28 | 100 | 39 min for both, at `6a19280` |
| ENCSR357VUN, ovary | 141.9 M | 91.3 M | 22.8 % | 65.5 % | 87.6 % | 0.94, 0.98 | 0.29 | 103, of both sets | 45 min, at `6a19280` |
| ENCSR380VKC, heart right ventricle | 118.0 M | 32.3 M | 37.2 % | 56.9 % | 89.4 % | 0.94, 0.97 | 0.22 | 101, of both sets | 29 min, at `6a19280` |
| ENCSR382HFH, peripheral blood mononuclear cell | 178.6 M | 22.6 M | 77.7 % | 51.2 % | 90.1 % | 0.93, 0.98 | 0.44 | 101, of both sets | 51 min, at `6a19280` |
| ENCSR386RDW, subcutaneous adipose tissue | 104.1 M | 32.3 M | 45.8 % | 61.1 % | 88.5 % | 0.95, 0.98 | 0.17 | 102, of both sets | 28 min, at `6a19280` |
| ENCSR386UFU, peripheral blood mononuclear cell | 163.7 M | 25.6 M | 70.1 % | 44.2 % | 89.6 % | 0.94, 0.96 | 0.36 | 101, of both sets | 42 min, at `6a19280` |
| ENCSR399LAD, uterus | 105.3 M | 50.3 M | 33.6 % | 63.8 % | 86.8 % | 0.92, 0.97 | 0.30 | 101, of both sets | 28 min, at `6a19280` |
| ENCSR407CCJ, cerebellum | 98.7 M | 7.5 M | 84.0 % | 62.4 % | 85.9 % | 0.98, 0.96 | 0.13 | 104, of both sets | 21 min, at `6a19280` |
| ENCSR408RHY, adrenal gland | 96.0 M | 34.3 M | 26.7 % | 49.7 % | 86.7 % | 0.88, 0.97 | 0.35 | 100, of both sets | 22 min, at `6a19280` |
| ENCSR417NJC, spleen | 115.7 M | 33.4 M | 27.7 % | 59.2 % | 88.6 % | 0.98, 0.97 | 0.23 | 101, of both sets | 25 min, at `6a19280` |
| ENCSR426RMA, heart left ventricle | 96.9 M | 20.9 M | 32.8 % | 51.3 % | 86.4 % | 0.97, 0.97 | 0.14 | 96, of both sets | 17 min, at `6a19280` |
| ENCSR431MXP, thyroid gland | 80.5 M | 34.6 M | 24.3 % | 54.8 % | 88.5 % | 0.95, 0.98 | 0.17 | 100, of both sets | 22 min, at `6a19280` |
| ENCSR635SXX, HCT116, replicate 1 | 40.6 M | 22.1 M | 18.8 % | 54.3 % | 85.7 % | 0.95, 0.95 | 0.26 | 98, of each of 2 sets | 20 min for both, at `6a19280` |
| ENCSR635SXX, HCT116, replicate 2 | 34.8 M | 20.8 M | 14.5 % | 50.5 % | 85.6 % | 0.94, 0.92 | 0.27 | 97, of each of 2 sets | 20 min for both, at `6a19280` |
| ENCSR900SLO, HCT116, replicate 1 | 33.5 M | 20.7 M | 14.9 % | 55.0 % | 85.7 % | 0.93, 0.94 | 0.28 | 97, of each of 2 sets | 20 min for both, at `6a19280` |
| ENCSR900SLO, HCT116, replicate 2 | 36.1 M | 22.3 M | 15.9 % | 56.9 % | 86.1 % | 0.94, 0.94 | 0.25 | 97, of each of 2 sets | 20 min for both, at `6a19280` |
| ENCSR384HWB, ascending aorta | 250.2 M | 12.2 M | 89.8 % | 56.8 % | 89.0 % | 0.96, 0.97 | 0.21 | 107, of both sets | 62 min, at `6a19280` |
| ENCSR431OQI, parotid gland | 181.5 M | 16.2 M | 83.0 % | 60.0 % | 89.3 % | 0.97, 0.96 | 0.14 | 105, of both sets | 40 min, at `6a19280` |
| ENCSR436JXW, Metastatic Breast Carcinoma in the Brain | 107.1 M | 13.8 M | 66.4 % | 64.9 % | 88.3 % | 0.95, 0.99 | 0.29 | 102, of both sets | 27 min, at `6a19280` |
| ENCSR443GRP, endodermal cell, replicate 1 | 50.0 M | 18.0 M | 48.8 % | 44.1 % | 87.5 % | 0.94, 0.98 | 0.26 | 98 | 30 min for both, at `6a19280` |
| ENCSR443GRP, endodermal cell, replicate 2 | 56.7 M | 18.8 M | 45.8 % | 46.1 % | 87.8 % | 0.94, 0.98 | 0.26 | 98 | 30 min for both, at `6a19280` |
| ENCSR473KVF, HEK293T, replicate 1 | 51.8 M | 33.9 M | 14.1 % | 60.9 % | 86.7 % | 0.92, 0.93 | 0.45 | 101 | 23 min for both, at `6a19280` |
| ENCSR473KVF, HEK293T, replicate 2 | 44.6 M | 31.7 M | 13.2 % | 63.1 % | 87.2 % | 0.92, 0.93 | 0.47 | 101 | 23 min for both, at `6a19280` |
| ENCSR478DAN, upper lobe of left lung | 203.3 M | 15.9 M | 83.7 % | 49.3 % | 86.6 % | 0.94, 0.97 | 0.23 | 102, of both sets | 57 min, at `6a19280` |
| ENCSR482XCK, ovary | 142.3 M | 81.8 M | 25.5 % | 61.6 % | 87.7 % | 0.90, 0.98 | 0.39 | 102, of both sets | 46 min, at `6a19280` |
| ENCSR484CAZ, cardiac septum | 115.9 M | 32.2 M | 51.9 % | 56.2 % | 89.7 % | 0.93, 0.97 | 0.24 | 102, of both sets | 29 min, at `6a19280` |
| ENCSR489FZB, T-cell | 116.1 M | 59.0 M | 35.8 % | 56.0 % | 89.4 % | 0.89, 0.96 | 0.47 | 101, of both sets | 41 min, at `6a19280` |
| ENCSR500IHG, breast | 86.6 M | 23.6 M | 38.2 % | 58.0 % | 88.2 % | 0.97, 0.99 | 0.26 | 100, of both sets | 20 min, at `6a19280` |
| ENCSR516YGD, adrenal gland | 132.2 M | 42.5 M | 42.4 % | 47.3 % | 87.7 % | 0.87, 0.98 | 0.31 | 101, of both sets | 36 min, at `6a19280` |
| ENCSR526QVD, ureter | 201.8 M | 22.4 M | 78.7 % | 59.7 % | 86.4 % | 0.97, 0.96 | 0.20 | 101, of both sets | 48 min, at `6a19280` |
| ENCSR526XOQ, NALM6, replicate 1 | 61.5 M | 16.5 M | 67.9 % | 52.9 % | 87.7 % | 0.94, 0.97 | 0.23 | 97 | 32 min for both, at `6a19280` |
| ENCSR526XOQ, NALM6, replicate 2 | 47.9 M | 20.3 M | 50.5 % | 52.3 % | 87.6 % | 0.94, 0.97 | 0.29 | 98 | 32 min for both, at `6a19280` |
| ENCSR528FMA, helper T cell | 116.9 M | 55.3 M | 40.9 % | 57.0 % | 89.1 % | 0.89, 0.97 | 0.38 | 100, of both sets | 39 min, at `6a19280` |
| ENCSR542IVL, testis | 123.3 M | 34.5 M | 29.3 % | 55.1 % | 86.7 % | 0.96, 0.98 | 0.14 | 99, of both sets | 27 min, at `6a19280` |
| ENCSR548GOG, stomach | 145.5 M | 31.4 M | 45.9 % | 54.7 % | 89.0 % | 0.96, 0.97 | 0.25 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR871CUV, HCT116, replicate 1 | 30.6 M | 10.9 M | 17.0 % | 51.3 % | 85.8 % | 0.89, 0.94 | 0.29 | 97, of each of 2 sets | 19 min for both, at `6a19280` |
| ENCSR871CUV, HCT116, replicate 2 | 39.4 M | 20.0 M | 18.7 % | 52.9 % | 86.2 % | 0.91, 0.94 | 0.31 | 98, of each of 2 sets | 19 min for both, at `6a19280` |
| ENCSR516KII, astrocyte, replicate 1 | 52.0 M | 3.5 M | 70.7 % | 30.6 % | 86.8 % | 0.91, 0.97 | 0.31 | 95 | 86 min for both, at `6a19280` |
| ENCSR516KII, astrocyte, replicate 2 | 181.2 M | 9.5 M | 90.7 % | 28.2 % | 86.6 % | 0.93, 0.96 | 0.26 | 87 | 86 min for both, at `6a19280` |
| ENCSR521BLL, psoas muscle | 173.1 M | 16.7 M | 84.7 % | 60.3 % | 86.8 % | 0.98, 0.98 | 0.17 | 101, of both sets | 51 min, at `6a19280` |
| ENCSR571OAW, mesothelial cell of epicardium, replicate 1 | 86.1 M | 3.0 M | 89.3 % | 51.7 % | 86.7 % | 0.95, 0.98 | 0.19 | 98 | 69 min for both, at `6a19280` |
| ENCSR571OAW, mesothelial cell of epicardium, replicate 2 | 210.8 M | 3.1 M | 95.8 % | 50.5 % | 86.8 % | 0.94, 0.98 | 0.20 | 95 | 69 min for both, at `6a19280` |
| ENCSR574ZMF, ovary | 109.5 M | 57.6 M | 30.9 % | 66.3 % | 87.4 % | 0.94, 0.98 | 0.26 | 101, of both sets | 36 min, at `6a19280` |
| ENCSR575EOB, Metastatic Breast Carcinoma in the Brain | 103.4 M | 21.0 M | 42.9 % | 56.2 % | 88.3 % | 0.94, 0.98 | 0.33 | 99, of both sets | 22 min, at `6a19280` |
| ENCSR575NNF, right lobe of liver | 92.3 M | 34.2 M | 30.6 % | 46.2 % | 88.2 % | 0.95, 0.98 | 0.25 | 101, of both sets | 25 min, at `6a19280` |
| ENCSR594WJV, cytotoxic T cell | 133.6 M | 20.8 M | 65.6 % | 49.0 % | 89.8 % | 0.86, 0.98 | 0.49 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR610POV, Metastatic Breast Carcinoma in the Brain | 89.8 M | 28.9 M | 27.0 % | 57.8 % | 86.7 % | 0.97, 0.98 | 0.19 | 100, of both sets | 19 min, at `6a19280` |
| ENCSR618ZHM, ileum | 102.4 M | 25.9 M | 22.4 % | 55.7 % | 87.9 % | 0.97, 0.98 | 0.18 | 98, of both sets | 19 min, at `6a19280` |
| ENCSR633OWM, pulmonary lymph node | 112.6 M | 34.3 M | 21.7 % | 58.6 % | 88.1 % | 0.95, 0.96 | 0.13 | 100, of both sets | 23 min, at `6a19280` |
| ENCSR636RVF, skeletal muscle tissue | 120.7 M | 32.4 M | 35.9 % | 60.1 % | 89.5 % | 0.97, 0.98 | 0.18 | 102, of both sets | 28 min, at `6a19280` |
| ENCSR642TRG, tibial artery | 95.9 M | 32.4 M | 37.4 % | 64.9 % | 89.0 % | 0.98, 0.98 | 0.18 | 103, of both sets | 24 min, at `6a19280` |
| ENCSR656ZDH, heart left ventricle | 132.7 M | 32.9 M | 51.5 % | 62.2 % | 87.1 % | 0.95, 0.97 | 0.24 | 102, of both sets | 29 min, at `6a19280` |
| ENCSR657PSE, aorta | 105.2 M | 9.8 M | 67.4 % | 51.4 % | 86.9 % | 0.97, 0.97 | 0.19 | 100, of both sets | 18 min, at `6a19280` |
| ENCSR660UDB, kidney | 93.4 M | 32.6 M | 39.2 % | 56.4 % | 86.5 % | 0.97, 0.97 | 0.20 | 100, of both sets | 26 min, at `6a19280` |
| ENCSR624CVP, peritoneum | 234.9 M | 2.9 M | 95.2 % | 40.6 % | 86.7 % | 0.95, 0.95 | 0.14 | 105, of both sets | 55 min, at `6a19280` |
| ENCSR632XIZ, skeletal muscle tissue | 188.0 M | 17.9 M | 80.5 % | 58.5 % | 89.7 % | 0.97, 0.98 | 0.15 | 102, of both sets | 49 min, at `6a19280` |
| ENCSR659YNL, left lung | 232.4 M | 39.6 M | 58.5 % | 49.6 % | 86.6 % | 0.97, 0.98 | 0.18 | 99, of both sets | 66 min, at `6a19280` |
| ENCSR676YGJ, heart left ventricle | 93.8 M | 35.6 M | 34.4 % | 57.3 % | 89.0 % | 0.91, 0.98 | 0.31 | 103, of both sets | 29 min, at `6a19280` |
| ENCSR679CMZ, testis | 104.4 M | 32.2 M | 25.5 % | 60.7 % | 88.3 % | 0.96, 0.98 | 0.13 | 100, of both sets | 24 min, at `6a19280` |
| ENCSR683FOJ, mesenteric fat pad | 211.1 M | 4.4 M | 94.5 % | 57.4 % | 87.9 % | 0.95, 0.96 | 0.20 | 110, of both sets | 43 min, at `6a19280` |
| ENCSR683YIA, Pfeiffer, replicate 1 | 68.7 M | 11.2 M | 79.3 % | 52.0 % | 89.3 % | 0.95, 0.98 | 0.20 | 99 | 32 min for both, at `6a19280` |
| ENCSR683YIA, Pfeiffer, replicate 2 | 34.9 M | 15.3 M | 46.9 % | 50.2 % | 89.2 % | 0.94, 0.98 | 0.25 | 99 | 32 min for both, at `6a19280` |
| ENCSR683YVU, helper T cell | 99.3 M | 35.8 M | 50.3 % | 60.1 % | 90.0 % | 0.89, 0.97 | 0.38 | 102, of both sets | 28 min, at `6a19280` |
| ENCSR687HZX, Metastatic Breast Carcinoma in the Brain | 110.4 M | 55.6 M | 27.1 % | 63.5 % | 87.8 % | 0.96, 0.99 | 0.30 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR694RPO, right lobe of liver | 88.6 M | 34.8 M | 29.7 % | 47.3 % | 89.1 % | 0.96, 0.97 | 0.18 | 100, of both sets | 25 min, at `6a19280` |
| ENCSR712UDA, peripheral blood mononuclear cell | 89.5 M | 25.9 M | 50.2 % | 63.1 % | 89.0 % | 0.85, 0.98 | 0.53 | 101, of both sets | 23 min, at `6a19280` |
| ENCSR723JIC, peripheral blood mononuclear cell | 122.2 M | 33.4 M | 46.4 % | 48.9 % | 89.9 % | 0.96, 0.96 | 0.28 | 101, of both sets | 33 min, at `6a19280` |
| ENCSR733DAS, HEK293T, replicate 1 | 60.8 M | 42.5 M | 15.0 % | 62.4 % | 87.0 % | 0.91, 0.91 | 0.51 | 101 | 28 min for both, at `6a19280` |
| ENCSR733DAS, HEK293T, replicate 2 | 44.0 M | 29.6 M | 15.9 % | 61.8 % | 86.9 % | 0.92, 0.93 | 0.49 | 100 | 28 min for both, at `6a19280` |
| ENCSR739MOQ, body of pancreas | 141.8 M | 32.0 M | 30.1 % | 56.2 % | 88.4 % | 0.96, 0.98 | 0.15 | 100, of both sets | 28 min, at `6a19280` |
| ENCSR740DLY, peripheral blood mononuclear cell | 156.8 M | 31.7 M | 50.7 % | 46.9 % | 89.4 % | 0.96, 0.96 | 0.30 | 100, of both sets | 33 min, at `6a19280` |
| ENCSR754LBG, duodenum | 81.9 M | 22.8 M | 25.3 % | 58.0 % | 88.9 % | 0.97, 0.98 | 0.16 | 99, of both sets | 18 min, at `6a19280` |
| ENCSR946MDO, gastroesophageal sphincter | 68.7 M | 33.9 M | 27.5 % | 56.0 % | 88.8 % | 0.90, 0.98 | 0.32 | 102, of both sets | 22 min, at `6a19280` |
| ENCSR756CCD, thyroid gland | 98.6 M | 42.6 M | 19.7 % | 55.9 % | 87.4 % | 0.96, 0.98 | 0.19 | 100, of both sets | 26 min, at `6a19280` |
| ENCSR757HMG, Peyer's patch | 129.1 M | 44.0 M | 27.6 % | 59.0 % | 89.2 % | 0.98, 0.98 | 0.17 | 101, of both sets | 30 min, at `6a19280` |
| ENCSR766KPR, ovary | 82.8 M | 41.0 M | 32.8 % | 65.8 % | 86.3 % | 0.94, 0.98 | 0.24 | 101, of both sets | 23 min, at `6a19280` |
| ENCSR769SLJ, transverse colon | 141.7 M | 44.4 M | 24.6 % | 57.5 % | 89.5 % | 0.98, 0.97 | 0.17 | 102 | 27 min, at `6a19280` |
| ENCSR784FKF, vermiform appendix | 131.2 M | 33.9 M | 28.8 % | 57.0 % | 88.3 % | 0.96, 0.97 | 0.35 | 99, of both sets | 26 min, at `6a19280` |
| ENCSR784YIV, colonic mucosa | 123.6 M | 38.2 M | 30.6 % | 56.4 % | 89.4 % | 0.97, 0.98 | 0.19 | 101, of both sets | 27 min, at `6a19280` |
| ENCSR795NHV, peripheral blood mononuclear cell | 118.9 M | 11.0 M | 80.8 % | 47.1 % | 86.9 % | 0.97, 0.98 | 0.30 | 98 | 28 min, at `6a19280` |
| ENCSR797AOQ, spleen | 131.8 M | 35.9 M | 28.3 % | 56.1 % | 88.9 % | 0.97, 0.97 | 0.16 | 100, of both sets | 28 min, at `6a19280` |
| ENCSR812JCT, heart left ventricle | 120.8 M | 32.7 M | 53.0 % | 48.2 % | 86.3 % | 0.95, 0.98 | 0.23 | 100, of both sets | 35 min, at `6a19280` |
| ENCSR821MIF, spleen | 89.5 M | 23.0 M | 29.8 % | 54.0 % | 87.2 % | 0.96, 0.98 | 0.40 | 100, of both sets | 17 min, at `6a19280` |
| ENCSR829KWG, natural killer cell | 105.1 M | 26.9 M | 61.3 % | 60.1 % | 88.9 % | 0.85, 0.97 | 0.43 | 102, of both sets | 32 min, at `6a19280` |
| ENCSR834OVY, peripheral blood mononuclear cell | 129.2 M | 31.1 M | 53.1 % | 50.1 % | 89.3 % | 0.91, 0.96 | 0.49 | 100, of both sets | 31 min, at `6a19280` |
| ENCSR845TMF, prostate gland | 94.7 M | 45.5 M | 19.0 % | 66.1 % | 89.4 % | 0.95, 0.98 | 0.17 | 100, of both sets | 26 min, at `6a19280` |
| ENCSR867EQV, HCT116, replicate 1 | 40.3 M | 23.5 M | 17.1 % | 48.0 % | 86.9 % | 0.94, 0.96 | 0.31 | 97, of each of 2 sets | 23 min for both, at `6a19280` |
| ENCSR867EQV, HCT116, replicate 2 | 43.6 M | 25.6 M | 16.5 % | 45.3 % | 86.6 % | 0.93, 0.95 | 0.30 | 97, of each of 2 sets | 23 min for both, at `6a19280` |
| ENCSR883HAT, uterus | 91.9 M | 37.9 M | 21.3 % | 57.3 % | 88.2 % | 0.93, 0.98 | 0.22 | 99, of both sets | 21 min, at `6a19280` |
| ENCSR934ZMQ, Metastatic Breast Carcinoma in the Ovary | 75.8 M | 29.3 M | 24.3 % | 58.9 % | 86.3 % | 0.97, 0.98 | 0.32 | 99, of both sets | 20 min, at `6a19280` |
| ENCSR966RLG, HCT116, replicate 1 | 36.7 M | 8.2 M | 28.9 % | 25.3 % | 82.0 % | 0.66, 0.91 | 0.35 | 96 | 18 min for both, at `6a19280` |
| ENCSR966RLG, HCT116, replicate 2 | 34.0 M | 8.2 M | 33.4 % | 26.1 % | 82.3 % | 0.66, 0.92 | 0.32 | 96 | 18 min for both, at `6a19280` |
| ENCSR990FJB, HCT116, replicate 1 | 30.9 M | 19.0 M | 14.7 % | 55.2 % | 85.8 % | 0.93, 0.94 | 0.28 | 98, of each of 2 sets | 18 min for both, at `6a19280` |
| ENCSR990FJB, HCT116, replicate 2 | 33.2 M | 17.9 M | 15.6 % | 54.3 % | 85.6 % | 0.93, 0.95 | 0.30 | 98, of each of 2 sets | 18 min for both, at `6a19280` |
| ENCSR794VAJ, sciatic nerve, **with lung, do not use** | 258.0 M | 60.1 M | 65.8 % | 62.3 % | 87.5 % | 0.84, 0.86 | 0.20 | 102, of both sets | 80 min, at `6a19280` |
| ENCSR794VAJ, sciatic nerve, without the files that hold lung: use this one | 94.1 M | 13.3 M | 64.7 % | 64.7 % | 87.3 % | 0.96, 0.98 with the first set | 0.17 | not comparable, that set holds only one of our two libraries | 23 min, at `6a19280` |
| ENCSR836XBB, rectum | 321.5 M | 91.0 M | 33.2 % | 58.2 % | 89.0 % | 0.97, 0.98 | 0.17 | 101, of both sets | 62 min, at `6a19280` |
| ENCSR841GXY, monocyte | 147.7 M | 32.9 M | 53.6 % | 35.1 % | 89.5 % | 0.96, 0.96 | 0.30 | 101, of both sets | 35 min, at `6a19280` |
| ENCSR845LKT, right lobe of liver | 157.3 M | 34.9 M | 47.2 % | 44.0 % | 89.9 % | 0.94, 0.98 | 0.18 | 100, of both sets | 37 min, at `6a19280` |
| ENCSR881RXX, anterior vena cava | 151.6 M | 22.7 M | 65.8 % | 59.2 % | 88.3 % | 0.98, 0.97 | 0.15 | 101, of both sets | 34 min, at `6a19280` |
| ENCSR883PPD, right cardiac atrium | 128.7 M | 28.4 M | 61.7 % | 57.5 % | 85.7 % | 0.94, 0.96 | 0.22 | 100, of both sets | 34 min, at `6a19280` |
| ENCSR888DKJ, Metastatic Breast Carcinoma in the Brain | 112.4 M | 10.2 M | 73.2 % | 64.1 % | 88.9 % | 0.91, 0.99 | 0.49 | 102, of both sets | 29 min, at `6a19280` |
| ENCSR889PCF, bile duct | 93.4 M | 32.9 M | 42.2 % | 56.4 % | 86.9 % | 0.92, 0.98 | 0.26 | 101, of both sets | 24 min, at `6a19280` |
| ENCSR889QVM, ovary | 95.1 M | 29.9 M | 37.6 % | 66.1 % | 85.8 % | 0.98, 0.98 | 0.19 | 101, of both sets | 20 min, at `6a19280` |
| ENCSR915VCN, cerebral cortex | 117.2 M | 34.1 M | 40.3 % | 55.5 % | 87.2 % | 0.90, 0.98 | 0.23 | 100, of both sets | 28 min, at `6a19280` |
| ENCSR928ZWP, lower leg skin | 80.2 M | 34.5 M | 28.8 % | 66.3 % | 87.8 % | 0.97, 0.99 | 0.15 | 101, of both sets | 29 min, at `6a19280` |
| ENCSR932TRR, HCT116, replicate 1 | 41.7 M | 18.8 M | 20.8 % | 47.9 % | 86.1 % | 0.94, 0.95 | 0.23 | 96, of each of 2 sets | 23 min for both, at `6a19280` |
| ENCSR932TRR, HCT116, replicate 2 | 37.1 M | 19.1 M | 18.3 % | 47.3 % | 86.1 % | 0.94, 0.95 | 0.25 | 96, of each of 2 sets | 23 min for both, at `6a19280` |
| ENCSR940QKZ, ovary | 105.3 M | 60.1 M | 28.4 % | 64.8 % | 86.5 % | 0.93, 0.98 | 0.32 | 103, of both sets | 33 min, at `6a19280` |
| ENCSR944DTY, SEM, replicate 1 | 24.6 M | 12.3 M | 43.4 % | 57.6 % | 88.7 % | 0.91, 0.97 | 0.33 | 98 | 25 min for both, at `6a19280` |
| ENCSR944DTY, SEM, replicate 2 | 54.9 M | 21.3 M | 56.2 % | 57.0 % | 88.7 % | 0.90, 0.97 | 0.34 | 98 | 25 min for both, at `6a19280` |
| ENCSR959JOB, right ventricle myocardium | 136.5 M | 31.9 M | 50.5 % | 57.2 % | 85.8 % | 0.94, 0.97 | 0.26 | 100, of both sets | 30 min, at `6a19280` |
| ENCSR961UBB, heart left ventricle | 109.6 M | 33.0 M | 44.0 % | 63.3 % | 87.4 % | 0.91, 0.94 | 0.20 | 101, of both sets | 29 min, at `6a19280` |
| ENCSR964OON, sternocleidomastoid | 76.7 M | 28.5 M | 20.9 % | 60.5 % | 87.7 % | 0.98, 0.98 | 0.20 | 99, of both sets | 18 min, at `6a19280` |
| ENCSR973QQI, ReNcell CX, replicate 1 | 44.1 M | 12.0 M | 54.3 % | 41.7 % | 86.7 % | 0.98, 0.97 | 0.23 | 102 | 22 min for both, at `6a19280` |
| ENCSR973QQI, ReNcell CX, replicate 2 | 31.1 M | 7.5 M | 59.2 % | 44.6 % | 87.2 % | 0.98, 0.98 | 0.18 | 103 | 22 min for both, at `6a19280` |
| ENCSR956DBV, suprapubic skin | 196.5 M | 13.2 M | 85.7 % | 59.4 % | 89.6 % | 0.97, 0.98 | 0.25 | 101, of both sets | 45 min, at `6a19280` |
| ENCSR967RHN, lower lobe of left lung | 162.1 M | 37.8 M | 55.1 % | 55.1 % | 86.7 % | 0.97, 0.96 | 0.20 | 87, of both sets | 36 min, at `6a19280` |
| ENCSR970ACM, adrenal gland | 170.3 M | 28.0 M | 70.3 % | 55.1 % | 88.5 % | 0.86, 0.98 | 0.34 | 101, of both sets | 40 min, at `6a19280` |
| ENCSR980TGS, Metastatic Breast Carcinoma in the Brain | 88.5 M | 35.9 M | 33.2 % | 58.8 % | 88.0 % | 0.88, 0.98 | 0.46 | 101, of both sets | 27 min, at `6a19280` |
| ENCSR983JFU, REH cell, replicate 1 | 62.1 M | 26.1 M | 52.0 % | 55.7 % | 88.2 % | 0.93, 0.96 | 0.29 | 98 | 37 min for both, at `6a19280` |
| ENCSR983JFU, REH cell, replicate 2 | 50.1 M | 23.7 M | 46.4 % | 55.4 % | 88.1 % | 0.90, 0.97 | 0.36 | 98 | 37 min for both, at `6a19280` |
| ENCSR992HBP, right lobe of liver | 87.9 M | 35.2 M | 23.0 % | 52.3 % | 88.7 % | 0.96, 0.98 | 0.20 | 100, of both sets | 23 min, at `6a19280` |
| ENCSR995FAO, mucosa of descending colon | 127.0 M | 34.2 M | 39.5 % | 55.1 % | 88.5 % | 0.96, 0.98 | 0.26 | 99, of both sets | 26 min, at `6a19280` |
| ENCSR997INZ, right atrium auricular region | 81.7 M | 39.8 M | 30.1 % | 55.5 % | 88.9 % | 0.93, 0.98 | 0.26 | 102, of both sets | 25 min, at `6a19280` |
| ENCSR997YHR, lung | 183.2 M | 8.9 M | 89.7 % | 40.6 % | 85.9 % | 0.92, 0.93 | 0.22 | 101, of both sets | 49 min, at `6a19280` |

- **Skeletal muscle ENCSR229XTQ: use, although `check_run.py` says "with care".** Only 32 % of its trimmed reads have one place; it ran before the pairs without RNA were left out, which is the probable cause (its unplaced reads were not looked at). The starts are ENCODE's (0.95 and 0.98), and 8.0 million different molecules are left.
- **Many copies, but enough different molecules:** the liver ENCSR243MVI (91 % copies, 8.4 million left), replicate 2 of Karpas-422, ENCSR245UIS (89 %, 3.3 million), and the psoas muscle ENCSR245HPE (81 %, 16.9 million). Use all three; the places are ENCODE's.
- **GM23338, ENCSR215OJB: use replicate 1 with care.** The line is made of induced pluripotent stem cells. In replicate 1, 5 of 8 genes of the brain are active, at 17 % of their level there; `check_run.py` does not report this for replicate 2. The two replicates agree at 0.80. Some cells of replicate 1 may have begun to turn into nerve cells; this was not looked up. The starts are ENCODE's in both (0.91 to 0.98).
- **Osteocytes made from the stem cells H9 ENCSR248SVP, and breast ENCSR374RDU: use. They are the first of this list at `6a19280`,** where a start just before a variant counts at its real base. The starts are ENCODE's as before (0.95 to 0.99 on both strands, 99 to 100 starts for 100 of ENCODE's), and moved by one or two bases the agreement falls to 0.22 to 0.27, so nothing has shifted. The two replicates of ENCSR248SVP agree at 0.97. In its replicate 2 only 20 % of the raw pairs held RNA; 6.0 million different molecules are left all the same.
- **"Beta cells of the pancreas" made from the stem cells H9 ENCSR262PWK: use with care, hardly any insulin.** Near the start of INS lie 1 and 0 ends per million, near IAPP none, while PDX1 (5 and 5), NKX6-1 (3 and 4) and CHGA (9 and 12) are active. So these look like cells on the way to beta cells. There is no PRO-cap of ripe islets here to compare with. The cells of another laboratory with the same name, RNA-seq ENCSR352JCY, have much insulin (2,295 and 5,693 TPM among the protein coding genes). `check_run.py` says "use". The replicates agree at only 0.77; replicate 2 has a quarter of the starts of replicate 1, which may be the reason. Our starts are ENCODE's (0.98 and 0.99).
- **Vagina ENCSR280NVT: use, but mostly as its muscle.** MYH11 (145 ends per million near its starts) and DES (56) are strong, KRT5, KRT13 and TP63 of the lining have none.
- **Five more fit their names by the ends near the starts of known genes:** the liver ENCSR269FMG (APOA1 538 per million, ALB 91), the gallbladder ENCSR282COG (KRT19 67, MUC5B 30), the lymph node of the bronchi ENCSR266TET (MS4A1 38), blood cells ENCSR250REI (CD4 13, CD3E 8, CD14 5; the reads are male, ENCODE names no sex) and the precursors of the pancreas's hormone cells ENCSR255MUU (PDX1 28 and 32, NEUROD1 29 and 31). The numbers are from tracks with one place per read, by `procap-genes.py`.
- **"Metastatic breast carcinoma in the brain" ENCSR813CRU: use with care, and not as a tumour of the breast; it looks like a serous carcinoma of the ovary.** Ends per million near the starts of genes, beside two other metastases of breast carcinoma, ENCSR810UBG (ovary) and ENCSR216FUJ (brain):

| Gene | ENCSR813CRU | ENCSR810UBG | ENCSR216FUJ | Usual in |
|---|---|---|---|---|
| PAX8 | 102 | 5 | 3 | ovary and tube |
| WT1 | 66 | 14 | 0 | ovary and tube |
| SOX17 | 71 | 7 | 14 | ovary and tube |
| EMX2 | 39 | 2 | 1 | ovary and tube |
| MUC16 | 34 | 0 | 0 | ovary and tube |
| GATA3 | 8 | 398 | 103 | breast |
| TRPS1 | 8 | 288 | 109 | breast |

  Our starts are ENCODE's (0.92 and 0.97), so it is the sample and not our run. This is a reading of genes, not a diagnosis; whether the woman had two tumours or the sample was exchanged is not known. `check_run.py` says "use".
- **Nerve cells made from the stem cells GM23338 ENCSR342WAR: use, although `check_run.py` says "with care".** It reports genes of the brain, at 64 and 61 % of their level there. That is what nerve cells should have: STMN2 96 and 133 ends per million, TUBB3 167 and 150, SNAP25 52 and 44, no POU5F1.
- **Neutrophils ENCSR282IJP: use; many copies.** 93 % of the reads are copies, but 5.7 million different molecules are left. CSF3R (122), CXCR2 (26) and FCGR3B (9) are active. CD14 has 21, so a few monocytes may be among them. The carotid artery ENCSR296MTV has 86 % copies and 8.4 million molecules (MYH11 182, ELN 108); use it.
- **T cells ENCSR296XBI: use.** CD4 (37), CD8A (13) and CD3E (8) are active, MS4A1 hardly (1). On the plus strand our starts, moved by one base, still correlate with ENCODE's at 0.49, in the blood cells ENCSR250REI at 0.43. It is no shift, but the same strong pair of starts on chromosome 1, 153,990,762 and 153,990,763, as in ENCSR216FUJ.
- **Nine more fit their names:** the left atrium ENCSR270EGA (MYH6 124, NPPA 70, MYL7 12), the left ventricles ENCSR290MPW and ENCSR294JPW (MYH7 57 and 56, MYL2 63 and 60), the pulmonary artery ENCSR368ARY (MYH11 86), the testis ENCSR305RPP (SYCP3 89, DAZL 12, STAR 25), the liver ENCSR331UGM (APOA1 796, ALB 203), the organoid of the pancreas ENCSR338WJS (EPCAM 95, PDX1 52), the neural crest cells made from H9 ENCSR321WCE (SOX10 235 and 200, FOXD3 23 and 27) and the breast carcinoma from the ovary ENCSR810UBG (GATA3 398, ESR1 195, PGR 255). No sex contradicts ENCODE.
- **The cerebellum ENCSR407CCJ: use, but not with ENCODE's sex, age and donor.** ENCODE names a woman of 51 years. The reads are male: UTY 33 ends per million, DDX3Y 26, KDM5D 14, USP9Y 8 and XIST 0, much as in the cerebellum ENCSR053UMZ (UTY 25, DDX3Y 17, XIST 0). In the cerebellum of a woman, ENCSR062QYF, these genes of chromosome Y have 0 and XIST 12. ENCODE's own tracks have the same male genes, so it is the sample or its record and not our run. It is a cerebellum (ZIC1 103, GABRA6 22, NEUROD1 22). 84 % of its reads are copies; 7.5 million different molecules are left.
- **The stem cells WTC11 ENCSR178XKL: use with care, each replicate alone.** Both are stem cells (LIN28A 107 and 126, SOX2 17 and 34, POU5F1 20 and 9) and male, but only 76 % of the active genes are within a factor of 2 between them. In two other pairs, SP-49 and HCT116 ENCSR900SLO, it is over 99 %. ENCODE's tracks show the same differences (75 %, r 0.99), so it is the samples and not our run. Depth is not the reason: 8.6 and 18.1 million molecules are counted. Replicate 1 has more ARRDC3 (1,060 against 110) and NR4A3 (86 against 6), replicate 2 more THY1 (451 against 65) and SHISA2 (695 against 132). Why is not known.
- **HCT116 before the drug, ENCSR635SXX (RAD21) and ENCSR900SLO (MED14): use; they are the controls for the two treated samples below.** 54 and 50 % of the ends lie near a known start in the first, 55 and 57 % in the second.
- **The fat under the skin ENCSR386RDW: use.** Of the genes of fat cells CEBPA has 233 ends per million, PLIN4 57, FABP4 45 and LIPE 32, but ADIPOQ and PLIN1 only 1; in the omental fat ENCSR926PFT they have 9 and 3. MYH11 (84) and DES (43) show that vessels are in it.
- **Ten more fit their names, and no sex contradicts ENCODE:** the uterus ENCSR399LAD (MYH11 240, HOXA11 108, PGR 104), the ovary ENCSR357VUN (FOXL2 162, STAR 85, WT1 69), the adrenal gland ENCSR408RHY (STAR 322, CYP17A1 112, CYP11B1 73), the thyroid ENCSR431MXP (PAX8 96, TG 82, NKX2-1 64, TPO 41), the spleen ENCSR417NJC (CR2 29, MS4A1 15, STAB2 12), the right ventricle ENCSR380VKC (MYH7 43, MYL2 42) and the left ventricle ENCSR426RMA (TNNT2 78, MYL2 39), the lymphoma cells SP-49 ENCSR353ZXW (SOX11 302 and 294, CD19 38 in both, CCND1 31 and 41), and mononuclear cells of the blood ENCSR382HFH and ENCSR386UFU (PTPRC 9 and 14, CSF3R 19 and 18, CD3E 2 and 3). Of the last two, ENCODE names no sex: the first is male, the second female.
- **The ascending aorta ENCSR384HWB: use, but not with ENCODE's sex, age and donor.** ENCODE names a woman of 53 years. The reads are male: UTY 65 ends per million, DDX3Y 32, USP9Y 15, KDM5D 5 and XIST 0; ENCODE's own tracks have the same active genes of chromosome Y. The RNA-seq of the ascending aorta that ENCODE lists for the same woman, ENCSR719PXC, is female (XIST 49.6 TPM, RPS4Y1, DDX3Y, UTY and KDM5D 0.0), so the sample of this PRO-cap is of another person. The tissue has genes of a vessel's wall (MYH11 71, COL1A1 57). It is the second such case after the cerebellum ENCSR407CCJ, which has another donor at ENCODE. 90 % of its reads are copies; 12.2 million molecules are left.
- **The parotid gland ENCSR431OQI: use; what makes saliva is weak in it.** FOXC1 has 142 ends per million, SOX10 75, ELF5 13 and FOXI1 13, but PRR4 only 6, AQP5 3 and STATH 1. The reads are male, ENCODE names no sex. 83 % are copies; 16.2 million molecules are left.
- **HCT116 with the protein CDK7 removed by a drug, ENCSR871CUV: use.** 51 and 53 % of the ends lie near a known start, as in seven other experiments with HCT116 (49 to 57 %), unlike those without RAD21 or MED14. In its control, the same cells before the drug, ENCSR990FJB, it is 55 and 54 %: hardly a difference.
- **Endoderm made in culture ENCSR443GRP: use.** CXCR4 (186 and 194), LEFTY1 (69 and 60), FOXA2 (54 and 61), SOX17 (45 in both) and CER1 (32 and 31) are active, POU5F1 is silent. XIST is silent too and no gene of chromosome Y is seen; ENCODE names a female embryo, whose cultured cells often lose XIST.
- **Thirteen more fit their names, and no sex contradicts ENCODE:** the metastasis of a breast carcinoma in the brain ENCSR436JXW (TRPS1 241, ERBB2 127, GATA3 98, ESR1 35), HEK293T with a change at the gene ZNF143 ENCSR473KVF (LHX1 38 and 37, SIX2 49 and 44, WT1 21 and 19), the lung ENCSR478DAN (NKX2-1 31, SFTPC 25), the ovary ENCSR482XCK (STAR 560, WT1 167, FOXL2 156), the septum of the heart ENCSR484CAZ (NPPA 76, MYL2 63, MYH7 48), T cells ENCSR489FZB (CD4 30, CD8A 24, CD3E 9), the breast ENCSR500IHG (GATA3 49, KRT19 41, KRT5 30), the adrenal gland ENCSR516YGD (STAR 175, CYP17A1 47), the ureter ENCSR526QVD (mostly its muscle: MYH11 110, DES 47; UPK2 1), the leukaemia cells NALM6 ENCSR526XOQ (IGLL1 179 and 144, CD19 23 and 24, DNTT 24 and 28), helper T cells ENCSR528FMA (CD4 52, CD3E 11, no CD8A), the testis ENCSR542IVL (SYCP3 144, STAR 25, DAZL 16) and the stomach ENCSR548GOG (MUC5AC 156, CLDN18 30, PGC 19). ENCODE names no sex for the two kinds of T cells: ENCSR489FZB is male, ENCSR528FMA female.
- **The kidney ENCSR660UDB: use, but not as a sample of the whole kidney; `check_run.py` says "do not use".** It finds none of its six genes of the kidney. The genes that make a cell a kidney cell are active: PAX8 (42 ends per million), EMX2 (40), PAX2 (39), CDH16 (10) and HNF1B (7), and TFCP2L1 (79) of the collecting ducts. The filters and the first tubules are missing (NPHS1 1, CUBN 0, SLC34A1 1, UMOD 0), and there is much muscle and connective tissue (MYH11 38, COL1A1 170). So it is probably a piece from the inside of the kidney, without the cortex; that is read from the genes, ENCODE does not say it.
- **Astrocytes made from the stem cells PGP-1 ENCSR516KII: use with care, not as grown astrocytes.** GFAP, AQP4 and S100B have no ends in either replicate, ALDH1L1 0 and 1; COL1A1 (431 and 353), COL1A2 (240 and 214) and TAGLN (77 and 75) are strong, as in cells of connective tissue. SLC1A3 (23 and 26), NFIB (22 and 27) and TUBB3 (82 and 102) would fit young cells of the nervous system. Only 31 and 28 % of the ends lie near a known start. The reads are male, as ENCODE says.
- **Cells of the epicardium made from the stem cells H9 ENCSR571OAW: use; many copies.** WT1 (21 and 24), HAND2 (37 and 30), LRRN4 (15 in both) and TBX20 (11 in both) are active, POU5F1 is silent. 89 and 96 % of the reads are copies; 3.0 and 3.1 million molecules are left. H9 is female, but replicate 2 has a few ends at genes of chromosome Y (UTY and DDX3Y 4 per million, in male samples of this list mostly 25 to 150), replicate 1 has 1; so a little of a male sample may have got into it.
- **Twelve more fit their names, and no sex contradicts ENCODE:** the psoas muscle ENCSR521BLL (DES 297, PITX2 233, ACTA1 105) and the skeletal muscle ENCSR636RVF (MB 266, DES 249, ACTA1 172), the ovary ENCSR574ZMF (WT1 120, FOXL2 115, STAR 109), two metastases of breast carcinoma in the brain, ENCSR575EOB (GATA3 173, TRPS1 103, ESR1 53) and ENCSR610POV (TRPS1 227, GATA3 150), the right lobe of the liver ENCSR575NNF (APOA1 144, ALB 32), killer T cells ENCSR594WJV (CD8A 33, CD3E 6; female, ENCODE names no sex), the ileum ENCSR618ZHM (APOA1 421, CDX2 219, VIL1 36), the lymph node of the lung ENCSR633OWM (MS4A1 29, PTPRC 10), the tibial artery ENCSR642TRG (MYH11 170), the left ventricle ENCSR656ZDH (TNNT2 48, MYH6 41, MYL2 40) and the aorta ENCSR657PSE (MYH11 196).
- **The testis ENCSR679CMZ: use; it has fewer germ cells than the two others.** SYCP3 has 68 ends per million near its starts, in the testes ENCSR305RPP and ENCSR542IVL 89 and 144; DAZL 3 (12 and 16), MAEL 6 (20 and 19), PIWIL1 4 (14 and 22), DDX4 4 (9 and 12). The genes of its other cells are as strong as there: GATA4 92 (80 and 65), NR5A1 69 (44 and 26), STAR 21 (25 in both). The donor was 54 years old; whether age is the reason is not known.
- **The peritoneum ENCSR624CVP and the fat of the mesentery ENCSR683FOJ: use, but not for the lining of the abdomen; many copies.** MSLN and UPK3B, genes of the lining, have no ends in either, KRT19 2 and 3; WT1 has 29 and 57. The peritoneum is mostly connective tissue (COL1A1 264, PDGFRA 50, MYH11 25). The mesentery has much of it too (COL1A1 246), and weak genes of fat cells (PLIN4 36, FABP4 31, ADIPOQ 7, PLIN1 5). 95 % of the reads of both are copies; 2.9 and 4.4 million different molecules are left, the places are ENCODE's (0.95 and 0.96).
- **HEK293T with the protein ZNF143 removed by a drug, ENCSR733DAS: use.** 62 % of the ends of both replicates lie near a known start, as in the same cells before the drug, ENCSR473KVF (61 and 63 %). At the starts of the gene ZNF143 itself there are 54 ends per million in both replicates, before the drug 139 and 136. The replicates agree at 0.96.
- **The same strong pair of starts, chromosome 1, 153,990,762 and 153,990,763,** is why helper T cells ENCSR683YVU, the blood cells ENCSR712UDA and the sphincter ENCSR946MDO still correlate with ENCODE's plus strand at 0.32 to 0.53 when moved by one base. It is no shift: unmoved it is 0.85 to 0.90, on the minus strand 0.97 and 0.98. HEK293T ENCSR733DAS has this pair and a second one at 28,506,043.
- **Thirteen more fit their names, and no sex contradicts ENCODE:** the skeletal muscle ENCSR632XIZ (DES 319, ACTA1 81, MYL2 73), the left lung ENCSR659YNL (SFTPB 54, NKX2-1 19, SFTPC 13), the left ventricle ENCSR676YGJ (MB 175, TNNT2 40, MYH6 23; PLIN4 162 and FABP4 72, so some fat may be in it), the lymphoma cells Pfeiffer ENCSR683YIA (IRF4 1,208 and 856, BCL6 237 and 241, CD19 25 and 17, MS4A1 18 and 21), helper T cells ENCSR683YVU (GATA3 96, CD4 50, CD3E 12, no CD8A), the metastasis of a breast carcinoma in the brain ENCSR687HZX (GATA3 509, ERBB2 334, ESR1 125), the right lobe of the liver ENCSR694RPO (APOA1 430, ALB 83), mononuclear cells of the blood ENCSR712UDA, ENCSR723JIC and ENCSR740DLY (PTPRC 23, 12 and 8, TBX21 85, 55 and 69), the pancreas ENCSR739MOQ (CPA1 94, CTRB1 68, PDX1 50), the duodenum ENCSR754LBG (APOA1 350, CDX2 232, PDX1 163) and the sphincter below the gullet ENCSR946MDO, which is its muscle (MYH11 257, SYNM 195, DES 121; KRT5 and KRT13 of the lining none). ENCODE names no sex for the blood cells: ENCSR683YVU and ENCSR723JIC are male, ENCSR712UDA and ENCSR740DLY female.
- **HCT116 with the protein SMARCA5 removed by a drug, ENCSR966RLG: use with care.** Only 25 and 26 % of its ends lie near a known start, as after the removal of RAD21 or MED14 (26 to 32 %); in the untreated HCT116 cells of this list it is 50 to 57 %. The replicates agree at 0.87. In its own control, the same cells before the drug, ENCSR932TRR, it is 48 and 47 %, so the treatment is the likely cause. The plus strand agrees with ENCODE at only 0.66 in both, and that is mostly the known wrong base of ENCODE, 16,727,288 on chromosome 1: ENCODE has 2,280 and 2,032 ends there, we have 1 and 2, but 1,219 and 924 at the real start nine bases before. Without this base the agreement is 0.85 and 0.87.
- **HCT116 with the protein SUPT16H removed by a drug, ENCSR867EQV: use.** 48 and 45 % of the ends lie near a known start, before the drug, ENCSR273JQN, 54 and 52 %; a small difference in both replicates, which agree at 0.96.
- **Peyer's patch ENCSR757HMG: use, but as the wall of the intestine and not as lymph tissue.** MS4A1 and CD19 of B cells have fewer than 3 ends per million, CR2 4 and CXCR5 8; in the appendix ENCSR784FKF MS4A1 has 15, CR2 12 and CXCR5 19. The lining of the intestine is strong (EPCAM 93, CDX2 83, CEACAM5 83, SATB2 36).
- **Natural killer cells ENCSR829KWG: use.** TBX21 (343), CD247 (60), PRF1 (30), GZMB (29), KLRD1 (16), KLRF1 (13) and NCAM1 (8) are active, CD8A hardly (3). That our starts moved by one base still correlate with ENCODE's, here at 0.43 and in the blood cells ENCSR834OVY at 0.49, is no shift: both have the strong pair of starts at 153,990,762 and 153,990,763 on chromosome 1, the natural killer cells a second one at 192,809,040.
- **Blood cells ENCSR795NHV: use; 81 % copies.** 11.0 million different molecules are left.
- **Twelve more fit their names, and no sex contradicts ENCODE:** the thyroid ENCSR756CCD (NKX2-1 85, PAX8 83, TG 63, TPO 53), the ovary ENCSR766KPR (FOXL2 114, WT1 92, STAR 89), the transverse colon ENCSR769SLJ (CEACAM5 193, CDX2 111, EPCAM 99) and the lining of the colon ENCSR784YIV (CDX2 108, EPCAM 98), the appendix ENCSR784FKF (CCR7 69, MS4A1 15), the spleens ENCSR797AOQ (CD8A 82, MS4A1 16) and ENCSR821MIF (CD8A 42, WT1 35, MS4A1 4), the left ventricle ENCSR812JCT (MB 172, TNNT2 139, MYL2 54), the prostate ENCSR845TMF (NKX3-1 188), the uterus ENCSR883HAT (PGR 165, HOXA11 155, ESR1 80), the metastasis of a breast carcinoma in the ovary ENCSR934ZMQ (KRT19 173, GATA3 144, TRPS1 127, ESR1 76) and mononuclear cells of the blood ENCSR834OVY (PTPRC 14, CD8A 12). ENCODE names no sex for the blood cells: ENCSR829KWG and ENCSR834OVY are male, ENCSR795NHV female.
- **The neck muscle ENCSR964OON: do not use as muscle, it is lung; `check_run.py` says "use".** The genes of muscle are missing (DES 5 ends per million, ACTA1, NEB, TTN and MYH2 under 3; in the skeletal muscle ENCSR636RVF 249, 172, 302, 80 and 7), those of the lung are there (SFTPB 25, NAPSA 21, NKX2-1 20, TBX4 21, FOXF1 48). Over all genes it is like the lungs ENCSR478DAN and ENCSR659YNL (correlation 0.89 and 0.86) and not like two skeletal muscles (0.50 and 0.60). ENCODE's own track is the same (1.00 with ours), so the sample or its name is wrong and not our run. Whose lung it is is not known.
- **The sciatic nerve ENCSR794VAJ: do not use the first run, about three quarters of whose counted ends are of lung; use the one without them.** ENCODE gives three pairs of files. The largest, ENCFF884TOM and ENCFF658WPT (163.9 of 258.0 million read pairs), is a second sequencing of library `EN34b`. It holds reads of two libraries. 29 % of its different read pairs with RNA are also in the first sequencing of `EN34b`, as they should be. But 4.0 % are in `HN3b`, a library of the neck muscle above, while the other libraries share 0.3 to 0.9 % (3 million pairs compared with 30 million, by the first 30 bases of both reads, which hold the random ones). The first sequencing of `EN34b` shares only 0.6 % with `HN3b`, so it is clean. ENCODE lists no second sequencing of `HN3b`, so its reads were probably given to `EN34b` when the lane was split by sample; that is a guess. How many reads are of lung was not counted; by the lung genes, at 68 to 81 % of their level in ENCSR964OON, it is about three quarters of the counted ends. In the first of ENCODE's two tracks, which holds only the library `EN34a`, the sample is a nerve (SOX10 56, PLP1 8, no NKX2-1; 87 % of the genes within a factor of 2 of the tibial nerve ENCSR077MAX; corrected on 30 December, counted over both strands), the second contains the wrong files. The run without them is `2026-12-30-PROcap-ENCSR794VAJ-without-ENCFF884TOM`, job 7063346, 23 minutes. **It is a nerve:** SOX10 58, PLP1 10, MPZ 34, PRX 123 ends per million (first run 16, 3, 38, 74), and no NKX2-1, SFTPB or SLC34A2 (first run 15, 17, 26). It has 99.9 % of the genes within a factor of 2 of ENCODE's first track and 86 % of the tibial nerve ENCSR077MAX. NAPSA keeps 7 ends per million, but they lie at a start further up (19:50,369,331) that the tibial nerve and ENCODE's first track have too; at the start used in lung (19:50,365,638) one end is left of 442. `check_run.py` says "use". It has 13.3 million starts and one replicate. No other experiment of this list with two sets of tracks shows such a difference between them (the two sets agree with ours within 0.08; ENCSR604EBH has one nearly empty set, which is known).
- **Three more samples named as women's are of men** (found by the lead with the new rule, counted again here): the sigmoid colon ENCSR179FHG (UTY 68, DDX3Y 31, XIST 0), the upper lobe of the left lung ENCSR347PQY (UTY 75, DDX3Y 40, XIST 0) and the metastasis of a lung tumour in the adrenal gland ENCSR673CJC (UTY 44, EIF1AY 14, DDX3Y 10, XIST 0). The tissues fit, the donor, sex and age do not; see [VALIDATION.md](VALIDATION.md).
- **The cerebral cortex ENCSR915VCN: use; the good one of the two of this list.** MBP 200, GFAP 129, PLP1 72, FOXG1 55, SNAP25 50 and SLC17A7 24 are active; 34.1 million different molecules are left, in the other, ENCSR675RBN, 0.2 million.
- **Monocytes ENCSR841GXY: use; the ends are more scattered.** 35 % lie near a known start, in the monocytes ENCSR093JST 46 %. VCAN (25), CD14 (15) and CSF3R (15) are active, CD3E and MS4A1 are not. The reads are female, ENCODE names no sex.
- **Fourteen more fit their names, and no sex contradicts ENCODE:** the rectum ENCSR836XBB (CDX2 148, EPCAM 120), the right lobe of the liver ENCSR845LKT (APOA1 658, ALB 177), the vena cava ENCSR881RXX (COL1A1 105, MYH11 53), the right atrium ENCSR883PPD (NPPA 77, MYH6 75, no MYL2), the metastasis of a breast carcinoma in the brain ENCSR888DKJ (ERBB2 704, GATA3 75, ESR1 63), the bile duct ENCSR889PCF (mostly connective tissue, COL1A1 287; SOX9 54, KRT7 12), the ovaries ENCSR889QVM (FOXL2 82, STAR 66) and ENCSR940QKZ (FOXL2 129, STAR 109), the skin of the leg ENCSR928ZWP (TP63 27, KRT5 10), HCT116 before the removal of SMARCA5 ENCSR932TRR, the leukaemia cells SEM ENCSR944DTY (CD79A 28 and 29, CD19 11 and 10), the right ventricle ENCSR959JOB (MB 190, TNNT2 61) and the left ventricle ENCSR961UBB (MB 102, MYL2 46), and the nerve stem cells ReNcell CX ENCSR973QQI (GFAP 139 and 164, SOX2 58 and 52). ENCODE names no sex for the rectum: it is female.
- **The skin above the pubic bone ENCSR956DBV: use, but a little of a man may be in it.** ENCODE names the woman ENCDO793LXB. XIST has 8 ends per million, but the genes of chromosome Y are not quite silent (KDM5D 3, UTY 2, DDX3Y, EIF1AY and ZFY 1 each), as in her peritoneum ENCSR624CVP. Three samples under her name are wholly male, see above. It is skin (TP63 53, KRT10 42, KRT5 38, KRT14 25). 86 % of the reads are copies, 13.2 million different molecules are left.
- **The lung ENCSR997YHR: use; many copies.** 90 % of its reads are copies, 8.9 million different molecules are left. SFTPB has 66, NAPSA 27, TBX4 26 and NKX2-1 11, but COL1A1 487: much of it is connective tissue.
- **The leukaemia cells REH ENCSR983JFU: use.** IGLL1 (55 and 43), DNTT (68 and 65), EBF1 (41 and 37), PAX5 (33 and 38), CD79A (25 and 23) and EPOR (7 and 8) are active. Neither XIST nor a gene of chromosome Y is seen; ENCODE's own track was not looked at for this.
- **Six more fit their names, and no sex contradicts ENCODE:** the lower lobe of the left lung ENCSR967RHN (FOXF1 49, SFTPB 34, NKX2-1 23), the adrenal gland ENCSR970ACM (STAR 233, CYP11A1 56, CYP17A1 22), the metastasis of a breast carcinoma in the brain ENCSR980TGS (ERBB2 1,204, GATA3 129, ESR1 77), the right lobe of the liver ENCSR992HBP (APOA1 154, ALB 71), the lining of the descending colon ENCSR995FAO (CEACAM5 140, CDX2 96) and the right atrium ENCSR997INZ (NPPA 326, MYH6 90, TNNT2 70).
- **The breast epithelium ENCSR393PGX is the first experiment of this list at `fa77410`.** Its starts are ENCODE's (0.99 on both strands, 100 starts for 100 of ENCODE's).
- **HCT116 with the protein MED14 removed by a drug, ENCSR718AQM: use with care.** Only 32 and 26 % of its ends lie near a known start, in both replicates, which agree at 0.93. MED14 is a part of Mediator, which genes need to start, so this may be the effect of the treatment: in the same cells before the drug, ENCSR900SLO, it is 55 and 57 %. The plus strand agrees with ENCODE at only 0.48 and 0.55 (0.62 and 0.67 before the second count), but that does not count against our run: it comes from one base, 16,727,288 on chromosome 1, where ENCODE has 6,571 and 6,686 ends and we have 2 and 1. Without the bases 16,727,260 to 16,727,320 the agreement is 0.98 in both, before and after the second count. ENCODE's base is wrong there (found by the lead): the reads lie in a gene of a transfer RNA and differ from the genome at their ninth base, probably a variant of these cells. The aligner drops everything before it, so ENCODE counts the start nine bases too far in. The first count left such reads out; the second has them at their real base, 7 to 11 bases before ENCODE's, about 7,000 ends in each replicate. ENCSR100EDZ below has the same: 0.79 and 0.89 on the plus strand, 0.94 and 0.96 without these bases.
- **HCT116 with the protein RAD21 removed by a drug, ENCSR100EDZ: use with care.** Only 30 and 31 % of its ends lie near a known start. In seven other experiments with HCT116 it is 49 to 57 %. Both replicates show it, and they agree at 0.87. Our starts lie on the same bases as ENCODE's, so it is the library and not our run. The same cells before the drug, ENCSR635SXX, have 54 and 50 %, so the treatment is the likely cause; a difference between the two preparations is not excluded.
- **A549, ENCSR219IHS: use; at many starts ENCODE's ends lie one base or more in front of ours.** The numbers of starts are alike (95 and 98 for 100 of ENCODE's), but base by base the two agree at only 0.70 to 0.80. On chromosome 1, at about 600 of ENCODE's 2,000 strongest bases of each strand, we have under a third of its ends; one base further into the RNA we have twice as many as ENCODE. So one start of ours is spread there over two bases or more. Ours repeat better: the two replicates correlate at 0.94 and 0.92 (plus and minus strand), ENCODE's two at 0.91 and 0.89. In 10 to 11 % of the reads the first base is unclear, against 1 to 7 % in the other experiments. The lead looked at the reads: one additional base in front of the RNA is not more frequent than elsewhere (3.0 and 3.5 %, against 3.6 to 4.9 % in five others), but more than three foreign bases are (11.0 and 10.3 %, against 3.2 to 5.1 %). We do not count reads of the second kind. What this foreign start is, and why ENCODE's ends lie in front of ours, is not known.
- **Tibial nerve ENCSR077MAX: use, although `check_run.py` says "with care".** It reports that 27 % of the reads have the same bases where random ones are expected. That is the adapter and no foreign library: in a sample of 100,000 reads of one of its three sequencing runs (ENCFF819HJH, ENCFF258NMC) more than half begin with it, so they hold no RNA. Since `d3e2c39` the pipeline does not count such reads for this warning, and it is gone. The starts are ENCODE's (0.97 and 0.98), and 64 % lie near a known start. 81 % of the reads are copies.
- **Cerebellum ENCSR053UMZ: use.** The minus strand agrees with ENCODE at only 0.79. On chromosome 1 one base stands out, 171,600,950: ENCODE has 8,106 ends there, its highest value of the strand, and we have 61. Why was not looked up. 83 % of the reads are copies.
- **Endothelial cells of the umbilical vein, ENCSR098LLB: ENCODE published the same reads twice,** in 2022 as two sets for the two sequencing runs and in 2025 as one. So "48" means 98 starts for 100 of the set of 2025 (chromosome 1).
- **Sigmoid colon ENCSR179FHG: use, although `check_run.py` says "with care".** Only 44 % of the trimmed reads have one place, and about half are not placed at all. The lead looked at 100,000 of those: 88 % are adapter without RNA. The starts are ENCODE's (0.97 on both strands), and 7.1 million different molecules are left.
- **The share of reads with one place looks too low in many of these runs** (found by the lead). Where two adapters were joined with only a part of the random bases, cutting the six bases of the barcode takes the start of the adapter with it. The trimmer then does not find the rest, and the pair goes to the aligner without any RNA. In about half of the PRO-cap samples this is half or more of the unplaced reads. The starts are hardly touched: in a part of the genome of four such runs, 61 of 4 million placed reads begin with the adapter. No run has to be repeated.
- **OCI-LY7, ENCSR335ZMZ: use replicate 1; replicate 2 is weak.** Of replicate 2 only 0.88 million different molecules are left, against 18.8 million, and 85 % of its reads are copies. The two agree at only 0.60. The places are right in both.
- **Breast carcinoma from a metastasis in the brain, ENCSR216FUJ: use.** On the plus strand our starts, moved by one base, still correlate with ENCODE's at 0.66. That is one very strong pair of starts side by side on chromosome 1 (153,990,762 and 153,990,763, with 33,633 and 43,260 ends) and no shift: unmoved it is 0.90 and 0.91, on the minus strand 0.99.
- **HCT116, eight of nine experiments (not ENCSR718AQM): ENCODE published the same reads twice,** in 2022 and in 2025, so the column "for 100 of ENCODE's" compares with each set alone.
- **The spinal cord ENCSR353JON: not worth using.** 91 % of its reads are copies and 0.25 million different molecules are left, under the limit of 0.3 million. ENCODE's track is as thin; the places are right.
- **The colon carcinoma ENCSR074XYR, from a metastasis in the brain: use it.** 6 of 8 genes of the intestine are there, at 8 % of their level in the intestine, as can be expected of a tumour of the colon. `check_run.py` said "do not use" for this until `ff4928e`.
- **The cerebral cortex ENCSR675RBN: not worth using.** Of 111 million pairs of reads 0.8 % have one place, and 0.24 million different molecules are left. ENCODE's tracks are as thin (ours hold 97 starts for 100 of theirs). `check_run.py` says "with care" and names genes of the intestine as well, at 2 % of their level there; with so few molecules that is uncertain. The reads are mostly adapter without RNA: 98 % of the unplaced ones that the lead looked at.
- **The omental fat ENCSR926PFT: use with care.** 92 % of its reads are copies, only 0.73 million different molecules are left, and ENCODE's track is as thin. The places are right, the strength of a start is not to be trusted. `check_run.py` now says "with care", since the lead extended its limit for few different ends to PRO-cap.
- **K562 of the Lis laboratory, ENCSR261KBX and ENCSR604EBH: use with care, best only replicate 2.** In both, replicate 1 has 22 % of its ends near a known start, replicate 2 has 49 %, and the two agree at only 0.53 and 0.49 by `check_run.py`. It is the libraries, not our run: base by base on chromosome 1 our two replicates correlate at 0.66 to 0.70, ENCODE's own two at 0.65 to 0.70. Between the two experiments replicate 2 agrees at 0.99, replicate 1 at 0.89 and 0.95. By ENCODE's description ENCSR604EBH was made without PCR. These libraries have no random barcode, so copies are not removed.
- **ENCSR604EBH:** two tracks of ENCODE with about 200 ends are not in the comparison; they fit the file ENCFF188AKV, which we left out.
- **H9, ENCSR359PWL, is the first of this list with two replicates:** they agree at 0.98 by `check_run.py`. The right ventricle has one replicate only.
- **Uterus:** ENCODE has two sets of tracks, which together hold as many starts as ours. That fits one set for each sequencing; it was not looked up.
- **The upper lobe of the lung, ENCSR347PQY, has more copies, 66 %.** ENCODE's two sets together hold more starts than ours. A molecule that was sequenced in both would be counted twice there; this was not tested.
- **Left out for now: ENCSR796JNK, LUHMES cells.** The lead found that 46 % of its reads begin with the barcode of a library without a cap, of another laboratory. Its run had begun before this was known: do not use it.
- **Left out: ENCSR149ZRX and ENCSR756TPG of the Lis laboratory.** They hold RNA without a cap as well, so not all of their ends are starts (found by the lead). The other two of this laboratory, ENCSR261KBX and ENCSR604EBH, run with their fixed barcode of 7 bases named in the sheet, and without the file ENCFF188AKV, whose 45,959 reads do not begin with it.

## 2026-12-27 — RAMPAGE batches 14 and 15 (R24), 27 libraries, the last ones: no new wrong organ, but the prostate ENCSR655HUL holds a good deal of testis; the written test holds over all 14 pairs

Jobs 7045991 and 7045993, `ends` at `0a7cd53`, 11 experiments each, 1 h 34 min and 1 h 36 min, 24 and 23 GB of memory. `linker_left` is 0 in all. Both shares in one place are counted from the raw reads. With them all 155 RAMPAGE experiments have run.

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Different ends | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|---|
| ENCSR841EQJ, replicate 1 | testis | 32.2 M | 92.4 % | 92.8 % | 15.1 M | 56 % | 3.1 % | 53 % |  |
| ENCSR848OYH, replicate 1 | tibial nerve | 47.8 M | 92.2 % | 91.4 % | 6.2 M | 57 % | 7.4 % | 87 % |  |
| ENCSR850NOP, replicate 1 | H4 | 29.9 M | 86.4 % | 92.2 % | 1.2 M | 89 % | 1.3 % | 96 % |  |
| ENCSR852KOV, replicate 1 | SK-N-DZ | 26.8 M | 88.1 % | 92.6 % | 5.6 M | 91 % | 0.9 % | 79 % | 0.80 |
| ENCSR852KOV, replicate 2 | SK-N-DZ | 36.2 M | 86.5 % | 91.8 % | 6.5 M | 86 % | 4.4 % | 82 % | 0.80 |
| ENCSR855GRG, replicate 1 | transverse colon | 47.5 M | 90.8 % | 90.6 % | 11.4 M | 60 % | 8.1 % | 76 % |  |
| ENCSR855LXJ, replicate 1 | OCI-LY7 | 28.1 M | 81.3 % | 89.4 % | 4.2 M | 84 % | 1.1 % | 85 % | 0.47 |
| ENCSR855LXJ, replicate 2 | OCI-LY7 | 21.6 M | 80.6 % | 89.3 % | 0.9 M | 73 % | 8.4 % | 96 % | 0.47 |
| ENCSR861MQP, replicate 1 | epithelial cell of proximal tubule | 29.8 M | 80.0 % | 89.9 % | 3.3 M | 89 % | 1.0 % | 89 % | 0.49 |
| ENCSR861MQP, replicate 2 | epithelial cell of proximal tubule | 20.4 M | 78.7 % | 85.5 % | 0.6 M | 88 % | 2.7 % | 97 % | 0.49 |
| ENCSR866SRG, replicate 1 | testis | 39.8 M | 91.3 % | 91.2 % | 19.9 M | 52 % | 2.1 % | 50 % |  |
| ENCSR877SCS, replicate 1 | right atrium auricular region | 43.9 M | 93.2 % | 94.1 % | 10.1 M | 66 % | 13.1 % | 77 % |  |
| ENCSR880BIV, replicate 1 | adrenal gland | 71.0 M | 87.0 % | other reads | 2.8 M | 72 % | 10.8 % | 96 % |  |
| ENCSR883KJV, replicate 1 | esophagus muscularis mucosa | 42.5 M | 92.2 % | 92.6 % | 6.4 M | 74 % | 9.3 % | 85 % |  |
| ENCSR887SSW, replicate 1 | spleen | 29.7 M | 90.0 % | 88.8 % | 7.4 M | 65 % | 2.5 % | 75 % |  |
| ENCSR909QWB, replicate 1 | breast epithelium | 42.0 M | 83.5 % | 82.0 % | 4.6 M | 50 % | 9.6 % | 89 % |  |
| ENCSR918MVG, replicate 1 | body of pancreas | 44.7 M | 89.2 % | 87.1 % | 4.9 M | 63 % | 6.0 % | 89 % |  |
| ENCSR930RDW, replicate 1 | esophagus squamous epithelium | 45.6 M | 90.8 % | 91.3 % | 3.6 M | 81 % | 7.6 % | 92 % |  |
| ENCSR930XIH, replicate 1 | adrenal gland | 45.3 M | 92.3 % | 92.0 % | 8.6 M | 80 % | 6.4 % | 81 % |  |
| ENCSR936TYP, replicate 1 | cardiac atrium fibroblast | 33.6 M | 86.6 % | 92.5 % | 3.4 M | 83 % | 2.1 % | 90 % | 0.48 |
| ENCSR936TYP, replicate 2 | cardiac atrium fibroblast | 24.9 M | 84.6 % | 90.0 % | 0.5 M | 84 % | 5.3 % | 98 % | 0.48 |
| ENCSR941SAZ, replicate 1 | right lobe of liver | 58.2 M | 87.4 % | 87.1 % | 12.2 M | 66 % | 9.9 % | 79 % |  |
| ENCSR949PHV, replicate 1 | GM23248 | 19.8 M | 76.7 % | 88.0 % | 2.8 M | 86 % | 1.3 % | 86 % | 0.69 |
| ENCSR949PHV, replicate 2 | GM23248 | 29.3 M | 76.6 % | 88.4 % | 2.6 M | 81 % | 5.2 % | 91 % | 0.69 |
| ENCSR954YVZ, replicate 1 | Peyer's patch | 42.1 M | 91.7 % | 91.5 % | 4.2 M | 51 % | 22.2 % | 90 % |  |
| ENCSR970OWZ, replicate 1 | adrenal gland | 54.6 M | 88.5 % | other reads | 10.4 M | 62 % | 17.2 % | 81 % |  |
| ENCSR983ICQ, replicate 1 | ovary | 39.6 M | 90.8 % | 90.7 % | 7.1 M | 66 % | 2.9 % | 82 % |  |

- **The prostate gland ENCSR655HUL probably holds about a tenth to a fifth of testis, not "a little", as I wrote before: do not use it.** Over eleven genes of the testis, its level is in the middle 19 % of that in the testis ENCSR841EQJ (11 to 40 %) and 8 % of that in the testis ENCSR866SRG (3 to 55 %). ENCSR841EQJ is from the same donor, has the same barcode, `GGATAC`, and was sequenced on the same flowcell in another lane. The other prostate, ENCSR671RMD, has none of ten of these genes and 13 ends at the last, PRM2. How the two came together is not known. The share is an estimate from gene levels, not a count of cells.

| Pair, batches 14 and 15 | Different ends of the smaller replicate | Barcodes | Expected | Agreement, limit 0.6 | On the fixed windows, limit 0.69 |
|---|---|---|---|---|---|
| SK-N-DZ, ENCSR852KOV | 5.7 M | `TGATAC`, `ATGCGT` | good | 0.80 | 0.84 |
| OCI-LY7, ENCSR855LXJ | 0.8 M | `AGCCTA`, `CCCTCT` | bad | 0.47 | 0.68 |
| cells of the proximal tubule, ENCSR861MQP | 0.6 M | `AGCCTA`, `CCCTCT` | bad | 0.49 | 0.57 |
| fibroblasts of the atrium, ENCSR936TYP | 0.5 M | `AGCCTA`, `CCCTCT` | bad | 0.48 | 0.59 |
| GM23248, ENCSR949PHV | 2.8 M | `GGATAC`, `ATTCGT` | good | 0.69 | 0.71 |

- **The result of [the written test](#rampage-replicates) over batches 11 to 16:** all 14 pairs agree as expected by the batch's own limit, 13 of 14 on the fixed windows; the exception is Karpas-422, ENCSR836WAX. All seven pairs with the barcodes `AGCCTA` and `CCCTCT` agree badly by both measures.
- **The test cannot tell the two causes apart:** all seven pairs with these barcodes also have under 2 M different ends in one replicate. The cells SK-N-DZ show the contrast: ENCSR786DTS with these barcodes agrees badly (0.54), ENCSR852KOV with others agrees well (0.80).
- **No library of batches 11 to 16 loses a quarter of its reads to the filter for low base quality.** The most is 21 %, in the neural cells ENCSR612EAO and the heart ENCSR724SZY. So none of them has to run again for this.
- **15 of 25 libraries have fewer reads in one place than at ENCODE;** the medians are 88.1 % and 90.7 %. The adrenal glands ENCSR880BIV and ENCSR970OWZ are not compared: each joins two pairs of files with two barcodes in one replicate, more reads than in ENCODE's number.

## 2026-12-27 — RAMPAGE batch 16 (R24), one experiment: liver cells made from stem cells, ENCSR985XGK; its replicates agree badly, as expected beforehand

Job 7045995, `ends` at `0a7cd53`, 7 min 23 s, 15 GB of memory. `linker_left` is 0. Both shares in one place are counted from the raw reads.

| Library | Ends counted | In one place: ours | ENCODE's | Different ends | Within 50 bases of an annotated start | Ribosomal | Copies |
|---|---|---|---|---|---|---|---|
| ENCSR985XGK, replicate 1 | 19.9 M | 89.4 % | 93.9 % | 2.2 M | 80 % | 3.1 % | 89 % |
| ENCSR985XGK, replicate 2 | 16.1 M | 89.8 % | 94.2 % | 1.0 M | 71 % | 12.6 % | 94 % |

- **The replicates agree badly, as [the written test](#rampage-replicates) expected** from the few different ends and from the barcodes `AGCCTA` and `CCCTCT`: 0.59 on the fixed windows, limit 0.69. The batch's own value, 0.21, cannot be compared with that of other batches, since this batch has no other library.
- The genes of the liver are strong (APOA2 7,733 and 29,885 per million, ALB 2,716 and 3,356). Weaker genes of the pancreas, the gut and the stomach are in both replicates (PRSS1, APOA4, TFF2). In cells made from stem cells this can be the cells themselves, so it is no sign of a mixed sample.
- The script of the test had passed over this pair without a word, because it looked for the nearest other library, which is missing here. It is mended; the pairs of batches 11 to 13 give the same as before.
- The filter for low base quality takes 7 to 8 % of the reads.

## 2026-12-27 — RAMPAGE batch 13 (R24), 16 libraries: no wrong organ; three of four pairs agree badly, as expected beforehand; a lung leaves a tiny trace in the other libraries of its lane

Job 7045989, `ends` at `0a7cd53`, 12 experiments, 1 h 38 min, 32 GB of memory. `linker_left` is 0 in all. Both shares in one place are counted from the raw reads.

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Different ends | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|---|
| ENCSR724SZY, replicate 1 | heart | 44.5 M | 56.0 % | 61.7 % | 8.0 M | 87 % | 1.1 % | 82 % |  |
| ENCSR738HKC, replicate 1 | upper lobe of left lung | 32.1 M | 91.7 % | 91.4 % | 8.0 M | 69 % | 3.3 % | 75 % |  |
| ENCSR743LXD, replicate 1 | adrenal gland | 43.3 M | 92.5 % | 92.3 % | 7.8 M | 71 % | 5.3 % | 82 % |  |
| ENCSR765LMM, replicate 1 | skeletal muscle myoblast | 35.0 M | 85.1 % | 91.4 % | 0.7 M | 89 % | 1.6 % | 98 % | 0.36 |
| ENCSR765LMM, replicate 2 | skeletal muscle myoblast | 5.7 M | 80.6 % | 87.9 % | 0.1 M | 80 % | 7.3 % | 99 % | 0.36 |
| ENCSR779OWH, replicate 1 | gastroesophageal sphincter | 51.2 M | 93.1 % | 91.5 % | 10.8 M | 55 % | 10.9 % | 79 % |  |
| ENCSR785OGK, replicate 1 | subcutaneous adipose tissue | 39.3 M | 90.2 % | 89.7 % | 7.1 M | 56 % | 4.8 % | 82 % |  |
| ENCSR786DTS, replicate 1 | SK-N-DZ | 30.0 M | 79.6 % | 88.6 % | 3.9 M | 86 % | 0.8 % | 87 % | 0.54 |
| ENCSR786DTS, replicate 2 | SK-N-DZ | 21.6 M | 77.3 % | 87.4 % | 1.3 M | 81 % | 4.0 % | 94 % | 0.54 |
| ENCSR790PBX, replicate 1 | upper lobe of left lung | 36.5 M | 92.0 % | 91.3 % | 12.0 M | 56 % | 6.2 % | 67 % |  |
| ENCSR792XFE, replicate 1 | stomach | 39.6 M | 85.3 % | 85.0 % | 12.7 M | 49 % | 5.3 % | 68 % |  |
| ENCSR824YLV, replicate 1 | NCI-H460 | 27.3 M | 89.2 % | 93.0 % | 5.5 M | 91 % | 1.1 % | 80 % | 0.78 |
| ENCSR824YLV, replicate 2 | NCI-H460 | 29.9 M | 87.9 % | 92.8 % | 5.7 M | 85 % | 5.1 % | 81 % | 0.78 |
| ENCSR833XGD, replicate 1 | sigmoid colon | 29.9 M | 91.0 % | 90.8 % | 4.5 M | 76 % | 2.5 % | 85 % |  |
| ENCSR836WAX, replicate 1 | Karpas-422 | 26.5 M | 79.7 % | 87.7 % | 1.9 M | 70 % | 5.8 % | 93 % | 0.43 |
| ENCSR836WAX, replicate 2 | Karpas-422 | 24.1 M | 78.4 % | 87.7 % | 2.2 M | 72 % | 8.1 % | 91 % | 0.43 |

- **The test written down in [the entry of batches 9 and 10](#rampage-replicates), four more pairs:**

| Pair | Different ends of the smaller replicate | Barcodes | Expected | Agreement, limit 0.6 | On the fixed windows, limit 0.69 |
|---|---|---|---|---|---|
| myoblasts, ENCSR765LMM | 0.05 M | `AGCCTA`, `CCCTCT` | bad | 0.36 | 0.47 |
| SK-N-DZ, ENCSR786DTS | 1.25 M | `AGCCTA`, `CCCTCT` | bad | 0.54 | 0.68 |
| NCI-H460, ENCSR824YLV | 5.3 M | `GGATAC`, `ATGCGT` | good | 0.78 | 0.83 |
| Karpas-422, ENCSR836WAX | 1.9 M | `GGATAC`, `ATGCGT` | bad | 0.43 | 0.76, good |

  With batches 11 and 12, all eight pairs agree as expected by the batch's own limit, and seven of eight on the fixed windows. Karpas-422 is the exception: it is just under the limit of 2 M different ends, and on the fixed windows its replicates agree well.
- **Replicate 2 of the myoblasts ENCSR765LMM is nearly empty:** 5.7 M counted ends, but only about 50,000 different ones. Do not use it.
- **A lung leaves a tiny trace in the three other libraries of its lane.** The lung ENCSR738HKC has 36,790 ends per million at SFTPC and 16,197 at SFTPB, a ratio of 2.3. The sigmoid colon ENCSR698NAQ, the spleen ENCSR329YVA and the prostate ENCSR655HUL, from the same lane, have 25, 19 and 6 at SFTPC, and nearly the same ratio (2.1, 2.4 and 2.1). That is 0.02 to 0.07 % of the lung's level, so probably single reads given to the wrong library of the lane. It matters only for genes that are extremely strong in a neighbour. The lane is not proven as the cause: replicate 2 of the heart ENCSR000AGN and replicate 1 of the muscle ENCSR000AGT have 18 and 15 at SFTPC, and no lung of ours is in their lanes.
- **9 of 16 libraries have fewer reads in one place than at ENCODE;** the medians are 86.6 % and 90.2 %.
- The filter for low base quality takes 21 % of the reads of the heart ENCSR724SZY, 3 to 18 % of the others.

## 2026-12-27 — RAMPAGE batches 11 and 12 (R24), 25 libraries: good, but one prostate sample probably also holds a little testis; the four pairs agree as expected beforehand

Jobs 7045985 and 7045987, `ends` at `0a7cd53`, 9 and 12 experiments, 1 h 26 min and 1 h 43 min, 27 and 25 GB of memory. `linker_left` is 0 in all. Both shares in one place are counted from the raw reads.

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Different ends | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|---|
| ENCSR611YXR, replicate 1 | omental fat pad | 33.3 M | 91.4 % | 91.7 % | 7.0 M | 65 % | 13.3 % | 79 % |  |
| ENCSR612EAO, replicate 1 | neural cell | 31.1 M | 68.3 % | 75.4 % | 9.6 M | 87 % | 0.2 % | 69 % | 0.84 |
| ENCSR612EAO, replicate 2 | neural cell | 34.1 M | 63.1 % | 69.9 % | 10.2 M | 86 % | 0.3 % | 70 % | 0.84 |
| ENCSR613JNT, replicate 1 | cardiac muscle cell | 63.6 M | 86.8 % | 92.4 % | 8.3 M | 80 % | 5.6 % | 87 % | 0.81 |
| ENCSR613JNT, replicate 2 | cardiac muscle cell | 74.8 M | 87.1 % | 92.4 % | 8.2 M | 61 % | 19.7 % | 89 % | 0.81 |
| ENCSR616JRI, replicate 1 | suprapubic skin | 36.1 M | 90.5 % | 91.7 % | 8.7 M | 51 % | 7.2 % | 76 % |  |
| ENCSR627SPU, replicate 1 | spleen | 28.9 M | 92.2 % | 91.7 % | 8.7 M | 60 % | 3.2 % | 70 % |  |
| ENCSR632GYF, replicate 1 | thoracic aorta | 39.3 M | 83.2 % | other reads | 16.5 M | 37 % | 9.6 % | 58 % |  |
| ENCSR649WDK, replicate 1 | transverse colon | 34.1 M | 91.2 % | 90.6 % | 5.5 M | 59 % | 13.4 % | 84 % |  |
| ENCSR655HUL, replicate 1 | prostate gland | 43.4 M | 92.0 % | 92.1 % | 5.2 M | 55 % | 4.5 % | 88 % |  |
| ENCSR663WYF, replicate 1 | mammary microvascular endothelial cell | 35.7 M | 89.4 % | 93.0 % | 8.6 M | 83 % | 1.4 % | 76 % | 0.82 |
| ENCSR663WYF, replicate 2 | mammary microvascular endothelial cell | 28.8 M | 88.4 % | 92.7 % | 4.0 M | 86 % | 3.9 % | 86 % | 0.82 |
| ENCSR669JBL, replicate 1 | esophagus muscularis mucosa | 45.8 M | 92.2 % | 92.5 % | 7.3 M | 73 % | 8.6 % | 84 % |  |
| ENCSR671RMD, replicate 1 | prostate gland | 43.5 M | 91.8 % | 92.2 % | 5.7 M | 63 % | 11.7 % | 87 % |  |
| ENCSR679TCM, replicate 1 | esophagus muscularis mucosa | 44.7 M | 93.0 % | 92.7 % | 9.4 M | 63 % | 3.9 % | 79 % |  |
| ENCSR686VRS, replicate 1 | stomach | 43.9 M | 76.7 % | 75.3 % | 6.1 M | 44 % | 17.5 % | 86 % |  |
| ENCSR688YRV, replicate 1 | transverse colon | 46.0 M | 82.5 % | 80.5 % | 6.4 M | 27 % | 33.4 % | 86 % |  |
| ENCSR698NAQ, replicate 1 | sigmoid colon | 39.5 M | 91.3 % | 89.8 % | 4.7 M | 69 % | 10.4 % | 88 % |  |
| ENCSR700NMZ, replicate 1 | Daoy | 30.3 M | 83.3 % | 90.3 % | 1.8 M | 91 % | 0.4 % | 94 % | 0.52 |
| ENCSR700NMZ, replicate 2 | Daoy | 27.3 M | 82.5 % | 85.0 % | 0.5 M | 88 % | 3.6 % | 98 % | 0.52 |
| ENCSR700YLA, replicate 1 | thyroid gland | 35.0 M | 91.8 % | 91.7 % | 6.0 M | 65 % | 11.3 % | 83 % |  |
| ENCSR706VZW, replicate 1 | tibial nerve | 38.1 M | 88.8 % | 86.9 % | 6.5 M | 40 % | 13.5 % | 83 % |  |
| ENCSR710LGT, replicate 1 | gastrocnemius medialis | 35.2 M | 92.4 % | 93.3 % | 7.0 M | 65 % | 7.7 % | 80 % |  |
| ENCSR713KWE, replicate 1 | Peyer's patch | 47.9 M | 91.4 % | 90.4 % | 10.1 M | 32 % | 18.6 % | 79 % |  |
| ENCSR722NWC, replicate 1 | tibial nerve | 43.5 M | 91.0 % | 89.8 % | 3.9 M | 57 % | 4.8 % | 91 % |  |

- **The test written down in [the entry of batches 9 and 10](#rampage-replicates) holds so far, with four pairs:**

| Pair | Different ends of the smaller replicate | Barcodes | Expected | Agreement, limit 0.6 | On the fixed windows, limit 0.69 |
|---|---|---|---|---|---|
| neural cells, ENCSR612EAO | 9.6 M | `GGATAC`, `ATGCGT` | good | 0.84 | 0.88 |
| heart muscle cells, ENCSR613JNT | 8.1 M | `GGATAC`, `ATGCGT` | good | 0.81 | 0.79 |
| endothelial cells, ENCSR663WYF | 3.9 M | `GGATAC`, `ATGCGT` | good | 0.82 | 0.83 |
| Daoy, ENCSR700NMZ | 0.5 M | `AGCCTA`, `CCCTCT` | bad | 0.52 | 0.62 |

- **The prostate gland ENCSR655HUL probably also holds a little testis.** The testis gene PRM1 has 1,435 per million counted ends. DDX4, DAZL and SYCP3 of the germ cells and INSL3 of the hormone cells of the testis are there too, with 32 to 70 per million, so it is not only sperm. Of the other libraries of batches 3 and 6 to 11, none has PRM1 above 4. The genes of the prostate are strong as well (KLK3 8,977). **Corrected with batch 14:** it is more than a little, about 8 to 19 % of the level in a testis; do not use this library, see the entry of batches 14 and 15.
- Two genes of the lung, looked at again with batch 13: SFTPC with 25 per million in the sigmoid colon ENCSR698NAQ comes probably from the lung in the same lane. SFTPB with 504 in the thyroid gland ENCSR700YLA is no trace of lung, since SFTPC is almost absent there (0.3); why it is high is not known.
- **14 of 24 libraries have fewer reads in one place than at ENCODE;** the medians are 90.7 % and 91.7 %. The thoracic aorta ENCSR632GYF is not compared: our replicate joins two files with two barcodes, twice as many reads as in ENCODE's number.
- The filter for low base quality takes 21 % of the reads of the neural cells ENCSR612EAO, 3 to 12 % of the others.
- Few ends near annotated starts, 27 to 40 %, in the transverse colon ENCSR688YRV, Peyer's patch, the aorta and the tibial nerve ENCSR706VZW. The transverse colon also has 33 % ribosomal reads.

## 2026-12-27 — `dna` on the male cat FcatDNA1 with the border between X and Y (R25): X after the border has one allele in every call, nothing else has changed

Job 7049095, `dna` at `567de7a`, 16 cores, 9 h 2 min, on the alignment of the first run. Compared with the first run (7041783, `25e41d2`), which knew no border:

| Calls that pass on X | First run | With the border |
|---|---|---|
| to 7,092,000, with two alleles | 62,205 | 62,205 |
| to 7,092,000, two different alleles | 42,190 | 42,190 |
| after 7,092,000, with two alleles | 165,755 | **0** |
| after 7,092,000, with one allele | 0 | **162,764** |
| after 7,092,000, two different alleles | 6,678 | 0 |

- **This is what a male should have.** The expectation was written down before the run ended.
- **All 12,547,772 other small variants are the same line by line:** position, alleles, filter and genotype.
- **Use this run for the genotypes of FcatDNA1 on X.** There is no truth set for this cat, so the accuracy of the calls was not tested. The structural variants were not compared.

## 2026-12-27 — `dna` on the male cat FcatDNA1 with the border between X and Y (R25): the first try failed on a bad node, the second finished

Commit `567de7a`. Job 7048529 failed after 18 min: `dysgu` crashed in its first stage with "Positional data is too large for BAM format" and a segmentation fault. The run began with the alignment of the first run, written anew by `reuse`. So the new file, the node and chance were tested, with `dysgu` alone, 8 cores:

| Alignment | Node | Job | Result |
|---|---|---|---|
| new | where the run failed | 7048649 | crashed after 3 min 34 s |
| of the first run | where the run failed | 7048650 | crashed after 2 min 37 s |
| new | another one, same type and system | 7048648 | finished in 32 min 22 s, 99,090 variants before the filter |
| of the first run | another one | 7041783, the first run | finished |

- **The node is the cause, not our file and not our code.** What is wrong with it is not known. It is left out of all runs from now on.
- `dysgu` ended with code 0 in both short tests although it had failed. Our step still stops, since `dysgu` then leaves no file. The lead searched the 30 logs of structural variants that we have: no other run has this error.
- The run went on as job 7049095 on another node and finished, see the entry above.

## 2026-12-27 — three RAMPAGE experiments without the filter for low base quality (R24): a clear gain where the filter took half of the reads, a small one elsewhere

<a id="rampage-quality"></a>
Job 7048721, `ends` at `6fb13bd` with `--set max_low_quality=100`, 28 min 40 s, 20 GB of memory, against the runs of batches 5 and 6 at `0a7cd53` with the usual 40. The other changes between the two commits do not touch these steps. The filter took 52 % of the reads of SJSA1 (ENCSR108KHH) and 10 % of those of the endometrial cells (ENCSR171YRA), the normal case.

| | SJSA1, replicate 1: with, without | replicate 2 | Endometrial cells, replicate 1 | replicate 2 |
|---|---|---|---|---|
| Raw reads with one place | 45 %, **88 %** | 46 %, **87 %** | 87 %, 94 % | 86 %, 94 % |
| the same at ENCODE | 77 % | 77 % | 93 % | 93 % |
| Ends counted | 12.1 M, 22.9 M | 11.6 M, 21.4 M | 36.2 M, 39.2 M | 36.4 M, 39.5 M |
| Different ends | 2.05 M, **2.97 M** | 1.22 M, **1.73 M** | 2.85 M, 3.02 M | 3.40 M, 3.60 M |
| Copies | 83 %, 87 % | 90 %, 92 % | 92 %, 92 % | 91 %, 91 % |
| Within 50 bases of an annotated start | 83.7 %, 86.4 % | 83.0 %, 85.5 % | 87.2 %, 87.5 % | 86.8 %, 87.0 % |
| On the right strand | 94.0 %, 93.9 % | 94.1 %, 94.0 % | 95.0 %, 95.0 % | 95.1 %, 95.1 % |
| Ends without a clear start, left out | 0.7 %, **2.9 %** | 0.8 %, **3.0 %** | 0.6 %, 0.7 % | 0.6 %, 0.7 % |

Agreement of the two replicates on chromosome 1, with and without the filter:

| Windows | SJSA1 | Endometrial cells |
|---|---|---|
| the same 11,374 for all experiments | 0.64, **0.67** | 0.750, 0.755 |
| 10 or more per million in one of the four runs | 0.25, **0.38** | 0.64, 0.65 |
| 50 or more per million in one of the four runs | 0.80, **0.83** | 0.89, 0.89 |

- **What the lead expected before the result came true for SJSA1:** more different ends (42 to 45 % more) and a better agreement of the replicates. The share near annotated starts rises as well, so the added reads do not look like noise.
- **For the endometrial cells nothing gets worse, and little gets better:** 6 % more different ends.
- The gain in different ends can be a little too high: a read with errors can be placed a few bases off and then counts as a new one. That was not tested. These are three experiments only, two of them from one lane.

**A third experiment, M059J (ENCSR507GYW),** job 7049212, same commit and setting, 13 min, 20 GB. It comes from the same lane as SJSA1, and the filter took 53 and 48 % of its reads. The lead wrote down before the result what to expect; all of it came true:

| | Expected | Replicate 1: with, without | Replicate 2: with, without |
|---|---|---|---|
| Different ends | at least 30 % more | 0.65 M, 0.92 M: **42 % more** | 0.26 M, 0.36 M: **36 % more** |
| Within 50 bases of an annotated start | at most one point lower | 87.7 %, **89.7 %** | 80.3 %, **83.3 %** |
| Raw reads with one place (ENCODE 75 and 79 %) | | 45 %, 86 % | 50 %, 89 % |
| Ends without a clear start, left out | | 1.5 %, 3.6 % | 0.6 %, 2.6 % |

- The agreement of the replicates on the fixed windows was expected not to fall: it is 0.51 with and **0.54** without the filter.
- **M059J stays a poor experiment.** Even now 96 and 98 % of its ends are copies, and in windows with 10 or more per million the replicates do not agree at all (0.08).

## 2026-12-27 — RAMPAGE batches 9 and 10 (R24), 32 libraries: good, no wrong organ; bad agreement of replicates goes with few different starts, and with one pair of barcodes

<a id="rampage-replicates"></a>
Jobs 7045981 and 7045983, `ends` at `0a7cd53`, 12 and 11 experiments, 1 h 37 min each, 25 and 22 GB of memory. `linker_left` is 0 in all. Both shares in one place are counted from the raw reads, so here they can be compared. "Different ends" are the counted ends without the copies.

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Different ends | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|---|
| ENCSR464UVO, replicate 1 | heart left ventricle | 42.0 M | 92.6 % | 93.0 % | 8.4 M | 51 % | 19.9 % | 80 % |  |
| ENCSR469ZUS, replicate 1 | glomerular endothelial cell | 34.3 M | 87.7 % | 93.5 % | 4.8 M | 76 % | 2.5 % | 86 % | 0.77 |
| ENCSR469ZUS, replicate 2 | glomerular endothelial cell | 43.3 M | 89.7 % | 94.2 % | 6.1 M | 56 % | 10.6 % | 86 % | 0.77 |
| ENCSR472PZH, replicate 1 | omental fat pad | 36.8 M | 91.8 % | 92.1 % | 4.0 M | 65 % | 19.1 % | 89 % |  |
| ENCSR477JQM, replicate 1 | thyroid gland | 37.6 M | 92.3 % | 92.9 % | 7.1 M | 62 % | 14.3 % | 81 % |  |
| ENCSR479BMI, replicate 1 | SK-N-DZ | 25.2 M | 86.5 % | 92.4 % | 5.3 M | 72 % | 1.2 % | 79 % | 0.47 |
| ENCSR479BMI, replicate 2 | SK-N-DZ | 17.6 M | 88.2 % | 93.2 % | 1.6 M | 64 % | 5.9 % | 91 % | 0.47 |
| ENCSR480WCN, replicate 1 | suprapubic skin | 44.2 M | 89.2 % | 89.0 % | 12.8 M | 25 % | 11.5 % | 71 % |  |
| ENCSR497BYB, replicate 1 | stomach | 41.6 M | 81.3 % | 79.0 % | 5.4 M | 53 % | 12.2 % | 87 % |  |
| ENCSR501EGS, replicate 1 | suprapubic skin | 30.0 M | 91.3 % | 92.2 % | 6.0 M | 59 % | 7.7 % | 80 % |  |
| ENCSR502DKA, replicate 1 | uterus | 44.2 M | 91.6 % | 91.3 % | 7.1 M | 69 % | 6.4 % | 84 % |  |
| ENCSR506WDZ, replicate 1 | SK-MEL-5 | 23.1 M | 74.2 % | 78.2 % | 6.2 M | 60 % | 1.2 % | 73 % | 0.47 |
| ENCSR506WDZ, replicate 2 | SK-MEL-5 | 19.2 M | 86.9 % | 91.1 % | 1.7 M | 63 % | 2.4 % | 91 % | 0.47 |
| ENCSR507GYW, replicate 1 | M059J | 10.9 M | 44.5 % | 75.3 % | 0.7 M | 88 % | 1.0 % | 94 % | 0.41 |
| ENCSR507GYW, replicate 2 | M059J | 11.4 M | 49.8 % | 78.6 % | 0.2 M | 80 % | 5.3 % | 98 % | 0.41 |
| ENCSR514XCC, replicate 1 | Peyer's patch | 41.6 M | 72.4 % | 70.1 % | 2.5 M | 30 % | 40.2 % | 94 % |  |
| ENCSR540CRO, replicate 1 | bronchus fibroblast of lung | 41.2 M | 84.3 % | 90.0 % | 2.5 M | 90 % | 1.1 % | 94 % | 0.67 |
| ENCSR540CRO, replicate 2 | bronchus fibroblast of lung | 34.5 M | 86.2 % | 90.6 % | 2.4 M | 88 % | 3.4 % | 93 % | 0.67 |
| ENCSR540YVD, replicate 1 | SJCRH30 | 31.0 M | 82.7 % | 89.5 % | 4.7 M | 89 % | 0.6 % | 85 % | 0.54 |
| ENCSR540YVD, replicate 2 | SJCRH30 | 16.2 M | 83.7 % | 89.7 % | 0.8 M | 81 % | 5.1 % | 95 % | 0.54 |
| ENCSR543DIO, replicate 1 | right lobe of liver | 40.9 M | 87.9 % | 87.8 % | 10.2 M | 67 % | 3.7 % | 75 % |  |
| ENCSR544IYF, replicate 1 | omental fat pad | 39.0 M | 86.1 % | 85.9 % | 3.5 M | 46 % | 8.9 % | 91 % |  |
| ENCSR554TZR, replicate 1 | right atrium auricular region | 34.5 M | 92.5 % | 93.0 % | 6.9 M | 70 % | 11.1 % | 80 % |  |
| ENCSR582BUX, replicate 1 | airway epithelial cell | 43.2 M | 85.2 % | 90.4 % | 6.0 M | 86 % | 1.5 % | 86 % | 0.73 |
| ENCSR582BUX, replicate 2 | airway epithelial cell | 35.1 M | 84.7 % | 89.4 % | 2.8 M | 83 % | 5.4 % | 92 % | 0.73 |
| ENCSR585QYX, replicate 1 | PC-3 | 29.3 M | 81.7 % | 88.4 % | 1.8 M | 76 % | 3.7 % | 94 % | 0.38 |
| ENCSR585QYX, replicate 2 | PC-3 | 30.1 M | 78.4 % | 85.8 % | 0.9 M | 70 % | 10.0 % | 97 % | 0.38 |
| ENCSR590VCR, replicate 1 | gastroesophageal sphincter | 35.0 M | 92.0 % | 91.7 % | 2.4 M | 70 % | 5.5 % | 93 % |  |
| ENCSR598TAK, replicate 1 | breast epithelium | 36.3 M | 90.0 % | 89.6 % | 7.6 M | 73 % | 5.1 % | 79 % |  |
| ENCSR601URL, replicate 1 | ovary | 39.8 M | 91.5 % | 91.4 % | 8.0 M | 74 % | 2.0 % | 80 % |  |
| ENCSR602PHV, replicate 1 | neural progenitor cell | 16.1 M | 88.4 % | 93.2 % | 1.6 M | 87 % | 1.4 % | 90 % | 0.61 |
| ENCSR602PHV, replicate 2 | neural progenitor cell | 24.5 M | 87.8 % | 93.0 % | 2.9 M | 83 % | 5.6 % | 88 % | 0.61 |

- **No library shows genes of a wrong organ in a large amount.** Nine of the libraries have the barcode `AGCCTA`, which was found with stomach on the flowcell D2H2TACXX, but all are on other flowcells and none shows stomach.
- **23 of 32 libraries have fewer reads in one place than at ENCODE.** The median is 87.3 %, at ENCODE 90.5 %.
- **M059J (ENCSR507GYW) loses 53 and 48 % of its reads to our filter for low base quality,** like ENCSR108KHH in batch 5. In the other 30 libraries it is 3 to 15 %. Both were sequenced in the same lane, C4UKAACXX lane 7.
- **Five of the nine experiments with two replicates agree badly (under 0.6):** PC-3 (0.38), M059J (0.41), SK-N-DZ and SK-MEL-5 (both 0.47) and SJCRH30 (0.54).

**What goes with bad agreement, in all 45 pairs of batches 2 to 10** (`rampage-pairs.py` in `.cache/runs`, not in git). Agreement is the rank correlation on chromosome 1.

| | Pairs | Agree under 0.6 | Median agreement | Different ends of the smaller replicate, median |
|---|---|---|---|---|
| Barcodes `AGCCTA` and `CCCTCT` | 20 | **19** | 0.46 | 1.6 M |
| Other barcodes, nearly always `GGATAC` and `ATGCGT` | 25 | **5** | 0.71 | 3.9 M |

- **The number of different ends in the smaller replicate describes the agreement best:** rank correlation 0.82. The share of copies, which the entries before this one named as the pattern, reaches 0.60, and the number of all ends 0.50. Of the 19 pairs with under 2 million different ends 18 agree badly, of the 26 others 6.
- **The barcodes probably act mostly through the number of different ends.** Three cell lines were measured with both kinds of barcodes:

| Cells | `AGCCTA` and `CCCTCT`: agreement, different ends | Other barcodes: agreement, different ends |
|---|---|---|
| SK-MEL-5 | 0.47, 1.7 M | 0.74, 3.5 M and 0.81, 4.9 M |
| HT1080 | 0.36, 0.6 M | 0.76, 3.9 M |
| NCI-H460 | 0.70, 2.7 M | 0.68, 2.6 M |

- For SK-MEL-5 and HT1080 pairs of both kinds were sequenced in the same lane, so the lane is not the reason. Whether the barcodes also do harm beyond that is open: with 2 to 3 million different ends, four of five pairs with `AGCCTA` and `CCCTCT` agree badly, and one of the seven others. Why they give fewer different ends is not known.
- **All of this was found by looking at the results, not predicted.** So the test is written down now, before batches 11 to 16 have run: of their pairs, those with under 2 million different ends in one replicate should mostly agree under 0.6, and most of the others not; and pairs with `AGCCTA` and `CCCTCT` should mostly agree under 0.6.
- A bad agreement does not mean that the strong starts are wrong. It was not tested here.
- **Added later the same day: the numbers for agreement depend on the batch, the pattern does not.** Each batch was compared on the windows that are strong in any of its own libraries, so 0.6 is not the same limit in each batch. All 45 pairs were compared again on one set of 11,374 windows (`rampage-common.py`). The rank correlation with the number of different ends is then 0.69, with the share of copies 0.47. The lower half of the pairs, up to 0.69, holds 16 of the 19 pairs with under 2 million different ends and 8 of the 26 others. With `AGCCTA` and `CCCTCT` the median is 0.60, with other barcodes 0.76. Batches 11 to 16 are judged in both ways: under 0.6 as written above, and up to 0.69 on this fixed set of windows.

## 2026-12-27 — a correction for RAMPAGE: per raw read, ENCODE has more reads in one place than we do, in 102 of 117 libraries

<a id="rampage-correction"></a>
No new run. The entries for RAMPAGE batches 1 to 8 said that each library has more reads in one place than at ENCODE. **That was wrong.** Our share was counted from the reads left after trimming, ENCODE's from the raw reads. Now both are counted from the raw reads (`rampage-raw-share.py` in `.cache/runs`, not in git):

| Batches | Libraries | With fewer reads in one place than at ENCODE | Median share, ours | Median share, ENCODE |
|---|---|---|---|---|
| 1 | 10 | 10 | 79.6 % | 84.3 % |
| 2 | 18 | 17 | 82.3 % | 89.2 % |
| 3 | 17 | 16 | 82.3 % | 88.9 % |
| 4 and 5 | 30 | 27 | 85.8 % | 90.0 % |
| 6 to 8 | 42 | 32 | 87.7 % | 91.5 % |

- **The reason is our filter for reads of low base quality.** It removes 10.2 % of the reads in the median library, from 2.5 to 52.1 %; all other filters together take 0.1 %. ENCODE aligns those reads, and many of them find one place.
- **The largest loss is in ENCSR108KHH (batch 5):** we place 45 and 46 % of its raw reads, ENCODE 77 %.
- In the tables below, "In one place: ours" is still the share of the trimmed reads. It is right as such, but it must not be compared with ENCODE's column.
- For 114 libraries, our run and ENCODE's aligner started from the same number of reads. In the other three (ENCSR069LRO, ENCSR260RBO, ENCSR458JVO) we have 1.8 to 1.9 times as many, so there each share is of its own reads.
- **CAGE is not affected:** per raw read, too, each library has more reads in one place than at ENCODE. The lead checked this and gives the shares in [VALIDATION.md](VALIDATION.md). The run log shows them per trimmed read there as well, up to 7.5 points higher.
- What the filter costs in the result was not tested. Most RAMPAGE reads are copies, so the lost reads may hold few new molecules.

## 2026-12-27 — `dna` on three cats (R11): plausible, no truth set; the border between X and Y is confirmed in the male

Jobs 7041782 to 7041784, commit `25e41d2`, 16 cores each, on the reference F.catus_Fca126_mat1.0. This reference has no Y chromosome. Variants are counted on chromosome A1, only those that pass the filter.

| Cat, reads | Job, time, memory | Mean depth | Aligned | Copies of X | Single bases on A1 | Insertions and deletions on A1 | Transitions per transversion | Two different alleles per two equal ones | Structural variants, whole genome |
|---|---|---|---|---|---|---|---|---|---|
| FcatDNA1, ERR14064517 | 7041783, 9 h 24 min, 107 GB | 42.8 | 99.8 % | 0.99; XY | 982,290 | 239,962 | 2.22 | 1.55 | 63,343 |
| 5165_Toothless, SRR31633376 | 7041782, 8 h 15 min, 90 GB | 39.0 | 99.9 % | 1.99; XX | 864,164 | 228,436 | 2.20 | **0.92** | 70,879 |
| SAMD00621764, DRR488561 | 7041784, 8 h 2 min, 81 GB | 27.4 | 99.9 % | 2.00; XX | 1,015,471 | 262,860 | 2.20 | 1.53 | 68,799 |

- **The border at 7,092,000 on X, which the lead had measured by the depth of this male, is confirmed by the alleles.** Share of the variants on X that have two different alleles; a male has them only where X and Y are alike:

| Part of X | FcatDNA1, male | SAMD00621764, female | 5165_Toothless, female |
|---|---|---|---|
| to 6,000,000 | 68.4 % | 67.1 % | 25.5 % |
| 6,000,001 to 7,092,000 | 64.4 % | 66.7 % | 1.4 % |
| 7,092,001 to 8,000,000 | **2.9 %** | 66.5 % | 2.9 % |
| 8,000,001 to 20,000,000 | **4.6 %** | 61.2 % | 3.1 % |

- 5165_Toothless says nothing about the border: she has two copies of X, but they are nearly the same here, also before the border. That fits her low 0.92 for all of A1, as in an inbred cat.
- This run called X of the male with two copies everywhere, since the border was not known then. **Do not use the genotypes of FcatDNA1 on X from this run.** The run with the border has the right ones (R25, job 7049095, entry above).
- **Many deletions have one size:** 31 to 35 % of them have 200 to 249 bases. That suggests a short mobile element of the cat, as SINEC in the dog; the sequence was not checked. In 5165_Toothless and SAMD00621764, 19,096 deletions are the same.
- Nothing points to a bad library: 0.4 to 1.2 % of the reads are chimeric, 224 to 625 translocations and 94 to 97 inversions pass, and few reads are lost where A and T are frequent (`at_dropout` 0.9 to 1.7 %).
- The files also hold 21,000 to 28,000 translocations that do not pass the filter. Use only those with `PASS`.

## 2026-12-27 — `dna` on HG006 and the whole second family: the prediction was right, both parents miss variants where the DNA is rich in A and T

Job 7044982, commit `25e41d2`, 16 cores, 5 h 24 min, 96 GB of memory. HG005 is the child, HG006 the father, HG007 the mother; the first two of them are in the entry of 26 December.

| | HG005 | HG006 | HG007 |
|---|---|---|---|
| Mean depth | 27.4 | 26.9 | 27.4 |
| Aligned | 99.87 % | 99.28 % | 99.48 % |
| Copies of X and Y | 0.98 and 0.92 | 0.94 and 0.86 | 1.90 and 0 |
| Structural variants | 16,974 | 17,695 | 16,365 |
| Reads lost where A and T are frequent (`at_dropout`) | 1.9 % | **11.0 %** | 8.6 % |
| Depth where 25 % and 20 % of the bases are G or C, 1 is the mean | 0.95 and 1.03 | **0.45 and 0.32** | 0.53 and 0.38 |
| **Single bases, F1** | **0.9958** | **0.9925** | **0.9939** |
| missed, false | 22,155 and 5,078 | 39,314 and 9,556 of 3,269,860 | 32,078 and 7,573 |
| **Insertions and deletions, F1** | **0.9954** | **0.9841** | **0.9874** |
| missed, false | 2,884 and 998 | 10,741 and 2,852 of 428,237 | 8,540 and 2,265 |
| Share of insertions and deletions missed | 0.7 % | **2.5 %** | 2.0 % |
| Median depth at those missed and found, sample of chromosome 4 | 20 and 29 | 5 and 23 | 5 and 26 |

- **The lead's prediction, written down before the result, was right:** HG006 has the highest `at_dropout` and misses at least as many insertions and deletions as HG007, about 2 %; it is 2.5 %. The order of the three is the same for `at_dropout`, single bases, and insertions and deletions. These are three genomes only.
- **The child fits its parents at 99.44 % of the places** on the 22 autosomes, in the first family 99.85 % (job 7047810, only where the trusted regions of all three overlap):

| | This family | The first family |
|---|---|---|
| Single bases | 99.51 % | 99.85 % |
| Insertions and deletions | 98.78 % | 99.83 % |
| All | 99.44 % | 99.85 % |
| Counter-check: child and father swapped, all | 77.75 % | 76.68 % |

- **Most of the misfits are variants that we missed in a parent, not false ones in the child.** On chromosome 4, in 1,179 of 2,859 misfits the child has a variant and neither parent has it. The truth set has a variant there for a parent in 1,104 of them (94 %). Compared by position only. The chromosomes with the worst fit are 13 and 4, those where HG007 missed the most.
- DeepVariant was trained on several of these people, so these scores can be better than for a new person.
- **On chromosome 20 alone the order is the same** (job 7047809 for HG006): F1 of HG005, HG007 and HG006 is 0.9979, 0.9974 and 0.9964 for single bases, and 0.9965, 0.9940 and 0.9908 for insertions and deletions.

## 2026-12-27 — the other 40 weak DNase-seq experiments (R23), still running: the first 29, and rules that were changed three times after results were seen

Arrays 7044604 to 7044607, `chromatin` at `92477cf`, one run for each experiment. All reads are here (jobs 7044600 to 7044603, 572 GB). The verdict of each run is made by a script. Only a fault that can be ours stops the waiting runs: under 80 % of the reads aligned, a linker that is not named, or under 80 % of our 1,000 strongest peaks in ENCODE's strict set. Tasks 5, 6 and 7 of the first array ended as failed only by the older rules.

| Experiment | Fragments | Aligned | Enrichment at starts | Our peaks | ENCODE's strict peaks that we have: all | the stronger half | by chance, stronger half |
|---|---|---|---|---|---|---|---|
| ENCSR000EKK, with a linker | 216.5 M | 88.4 % | 5.9 | 363,394 | 92.0 % | 99.9 % | 9.9 % |
| ENCSR000EMA, replicate 1 | 14.1 M | 95.7 % | 19.7 | 104,043 | 96.6 % | 99.7 % | 3.3 % |
| ENCSR000EMA, replicate 2 | 15.9 M | 95.0 % | 18.6 | 106,443 | 96.3 % | 99.6 % | 3.4 % |
| ENCSR000EOM, replicate 1 | 15.9 M | 98.9 % | 9.2 | 95,468 | 96.8 % | 99.7 % | 2.7 % |
| ENCSR000EOM, replicate 2 | 19.4 M | 99.4 % | 8.1 | 87,456 | 97.1 % | 99.7 % | 2.8 % |
| ENCSR014FPY | 17.9 M | 98.7 % | 9.2 | 97,010 | 97.8 % | 99.6 % | 2.4 % |
| ENCSR813CKU | 29.1 M | 97.3 % | 10.8 | 131,380 | 97.8 % | 99.7 % | 4.3 % |
| **ENCSR760QZM, transverse colon** | 93.1 M | 99.9 % | 7.3 | 234,769 | **51.5 %** | 93.8 % | 7.8 % |
| **ENCSR978QUT, testis** | 85.8 M | 99.9 % | **2.6** | 494,532 | **26.4 %** | **47.1 %** | 13.7 % |
| **ENCSR278SKG, right atrium** | 101.5 M | 99.9 % | 4.8 | 521,262 | **32.3 %** | **58.6 %** | 14.6 % |
| **ENCSR401ESD, tibial nerve** | 84.9 M | 99.9 % | 3.8 | 478,678 | **27.5 %** | **50.1 %** | 13.5 % |
| **ENCSR944JCE, muscle layer of the esophagus** | 78.9 M | 99.9 % | 5.3 | 256,941 | **18.5 %** | **36.2 %** | 6.1 % |
| **ENCSR362ZFC, beta cells of the pancreas** | 98.8 M | 99.9 % | 7.2 | 447,580 | **50.0 %** | 84.3 % | 12.8 % |
| **ENCSR641ZPF, stomach** | 94.2 M | 99.9 % | 4.6 | 424,711 | **37.1 %** | **66.2 %** | 12.3 % |
| **ENCSR437AYW, vagina** | 88.9 M | 99.9 % | 3.6 | 426,916 | **30.9 %** | **56.3 %** | 11.6 % |
| **ENCSR999TSD, coronary artery** | 95.4 M | 99.9 % | 4.7 | 377,920 | **36.1 %** | **64.9 %** | 9.4 % |
| **ENCSR391YAV, sigmoid colon** | 87.9 M | 99.9 % | 5.4 | 333,487 | **26.1 %** | **49.7 %** | 9.3 % |
| **ENCSR783OCW, inner lining of the esophagus** | 65.4 M | 99.9 % | 3.6 | 371,716 | **19.0 %** | **35.3 %** | 8.7 % |
| **ENCSR154OUQ, fat of the omentum** | 98.4 M | 99.9 % | 4.0 | 519,915 | **26.7 %** | **48.4 %** | 12.7 % |
| ENCSR092OFK, skin of an embryo | 27.7 M | 95.1 % | 7.7 | 81,309 | 95.5 % | 99.3 % | 2.1 % |
| ENCSR000ENR, foreskin fibroblasts, replicate 1 | 24.0 M | 98.3 % | 11.3 | 139,823 | 97.4 % | 99.7 % | 4.3 % |
| ENCSR000ENR, replicate 2 | 17.1 M | 98.5 % | 14.9 | 92,546 | 96.9 % | 99.7 % | 2.9 % |
| ENCSR986YWZ, inferior parietal cortex | 134.2 M | 97.5 % | 8.3 | 258,624 | 94.6 % | 99.6 % | 8.5 % |
| ENCSR257CIZ, kidney tubule cells with cisplatin | 122.9 M | 97.8 % | 9.8 | 182,667 | 94.0 % | 99.3 % | 5.9 % |
| ENCSR000EOI, fibroblasts of the periodontal ligament, replicate 1 | 127.2 M | 98.9 % | 7.3 | 241,173 | 89.7 % | 98.8 % | 8.6 % |
| ENCSR000EOI, fibroblasts of the periodontal ligament, replicate 2 | 15.3 M | 98.4 % | 16.9 | 110,542 | 96.9 % | 99.7 % | 3.3 % |
| ENCSR754LIN, H9 stem cells in G1, replicate 1 | 69.4 M | 99.3 % | 12.3 | 198,921 | 94.6 % | 99.6 % | 6.0 % |
| ENCSR754LIN, H9 stem cells in G1, replicate 2 | 74.7 M | 99.5 % | 5.9 | 219,290 | 98.6 % | 100.0 % | 5.7 % |
| ENCSR435NHO, face of an embryo, replicate 1 | 35.8 M | 99.6 % | 12.5 | 130,109 | 95.4 % | 99.2 % | 4.0 % |
| ENCSR435NHO, face of an embryo, replicate 2 | 38.2 M | 99.0 % | 9.5 | 114,659 | 91.2 % | 98.9 % | 3.3 % |
| ENCSR859CZM, occipital lobe of the brain | 98.5 M | 98.8 % | 10.5 | 242,309 | 90.2 % | 99.7 % | 7.1 % |
| ENCSR785BDQ, podocytes of a child, replicate 1 | 119.6 M | 96.9 % | 17.5 | 157,661 | 88.7 % | 98.3 % | 5.8 % |
| ENCSR785BDQ, podocytes of a child, replicate 3 | 98.0 M | 96.7 % | 10.0 | 162,179 | 95.2 % | 99.5 % | 5.1 % |
| ENCSR382JUJ, superior temporal gyrus of the brain | 231.1 M | 98.8 % | 7.7 | 292,127 | 83.7 % | 97.9 % | 10.3 % |
| ENCSR207TUX, stem cells of the amnion | 140.0 M | 99.5 % | 9.5 | 198,937 | 94.9 % | 99.7 % | 5.7 % |
| ENCSR136KEL, epithelial cells of the kidney's filters, replicate 1 | 113.8 M | 96.9 % | 9.1 | 150,481 | 96.2 % | 99.4 % | 4.9 % |
| ENCSR136KEL, replicate 2 | 102.1 M | 97.9 % | 9.8 | 253,840 | 94.2 % | 99.6 % | 7.5 % |

- **The rule was changed after ENCSR760QZM was seen, so its pass is no independent test.** The old rule asked for 80 % of all strict peaks. This run broke it and stopped the others. The lead then agreed to ask for 80 % of the stronger half, by ENCODE's own signal. The other 34 experiments are the test of the new rule; the first of them, the testis, fails it.
- **ENCSR760QZM: use with care, only the strong peaks.** We miss ENCODE's weak peaks. In five equal groups from the weakest to the strongest we find 0.2, 6.5, 53.1, 95.7 and 99.8 %. In our own reads these groups have 1.2, 1.5, 2.1, 3.9 and 8.5 times the signal of the places 2,000 bases beside them.
- **This is a difference between our method and ENCODE's:** its older set of peaks from the same reads has 93.1 % of the strict ones. The sample is deep and weakly enriched, and ENCODE's method then calls very small rises. Which of these are real is not known.
- **ENCSR978QUT, testis: not worth using, a poor library.** Its enrichment at the starts of genes is 2.6, in the 26 others 3.6 to 19.7. Of our 1,000 strongest peaks 88 % are ENCODE's, of the next 4,000 26 %, and after that about 4 %. So our 494,532 peaks are mostly not to be trusted. The lead lets the quality report of `chromatin` warn about such a library.
- **A second change, after the testis was seen:** a run that fails the peak rule is marked "not worth using" and does not stop the others, if its enrichment is under 3 and ENCODE gives the library its worst mark for signal ("extremely low spot score"). If only one is true, the waiting runs are held. The mark alone says little here, since 35 of these 40 experiments have it: they were chosen for their weak signal.
- **A third change, after the right atrium was seen** (the lead agreed): ENCODE's share of peaks no longer stops anything, it only describes the sample. A deep, weakly enriched sample breaks such a rule without any fault in our steps. Of our 1,000 strongest peaks, 88 to 100 % are ENCODE's in all 27 experiments.
- **ENCSR401ESD, tibial nerve: use only the strongest peaks,** like the right atrium. 99.5 % of our 1,000 strongest are ENCODE's. It is the first result under the present rule. Its enrichment of 3.8 is above the limit of 3, below which a sample counts as not worth using.
- **ENCSR944JCE, muscle layer of the esophagus: use only the strongest peaks.** It has the smallest share of ENCODE's strict peaks so far, 18.5 %, but 99.8 % of our 1,000 strongest are ENCODE's. The run took 57 min and 67 GB.
- **ENCSR362ZFC, beta cells of the pancreas: use with care, only the strong peaks,** like the transverse colon. ENCSR092OFK, ENCSR000ENR, ENCSR986YWZ, ENCSR257CIZ, ENCSR000EOI, ENCSR754LIN, ENCSR435NHO, ENCSR859CZM, ENCSR785BDQ and ENCSR382JUJ are worth using.
- **Use only the strongest peaks of six more tissues:** ENCSR641ZPF, stomach, ENCSR437AYW, vagina, ENCSR999TSD, coronary artery, ENCSR391YAV, sigmoid colon, ENCSR783OCW, inner lining of the esophagus, and ENCSR154OUQ, fat of the omentum. In all six, 99.6 to 100 % of our 1,000 strongest are ENCODE's.
- **A counter-check of the present rule:** the peaks of a good sample, ENCSR813CKU, and of the right atrium, moved by 100,000 bases, are both stopped: 2.0 and 7.9 % of the 1,000 strongest are then ENCODE's.
- **ENCSR278SKG, right atrium: use only the strongest peaks.** Our strongest 5,000 are all ENCODE's, down to 20,000 it is 74 %, down to 50,000 17 %, and after that about 11 %.
- **How many peaks to trust, by our own q-value (column 9).** The lead found that of the peaks with a q-value of 20 or more, 85 to 100 % are in ENCODE's default set, in every sample. So this number is given for each sample, not a rank:

| Sample | Our peaks | With a q-value of 20 or more |
|---|---|---|
| ENCSR000EKK | 363,394 | 99,838 |
| ENCSR000EMA, replicate 1 | 104,043 | 51,437 |
| ENCSR000EMA, replicate 2 | 106,443 | 51,738 |
| ENCSR000EOM, replicate 1 | 95,468 | 37,182 |
| ENCSR000EOM, replicate 2 | 87,456 | 26,710 |
| ENCSR014FPY | 97,010 | 20,378 |
| ENCSR813CKU | 131,380 | 38,937 |
| ENCSR760QZM, transverse colon | 234,769 | 48,624 |
| ENCSR278SKG, right atrium | 521,262 | 30,503 |
| ENCSR401ESD, tibial nerve | 478,678 | 15,393 |
| ENCSR944JCE, muscle layer of the esophagus | 256,941 | 19,860 |
| ENCSR362ZFC, beta cells of the pancreas | 447,580 | 36,145 |
| ENCSR641ZPF, stomach | 424,711 | 22,840 |
| ENCSR437AYW, vagina | 426,916 | 19,695 |
| ENCSR999TSD, coronary artery | 377,920 | 24,869 |
| ENCSR391YAV, sigmoid colon | 333,487 | 21,450 |
| ENCSR783OCW, inner lining of the esophagus | 371,716 | 10,337 |
| ENCSR154OUQ, fat of the omentum | 519,915 | 17,164 |
| ENCSR092OFK, skin of an embryo | 81,309 | 13,360 |
| ENCSR000ENR, foreskin fibroblasts, replicate 1 | 139,823 | 55,581 |
| ENCSR000ENR, replicate 2 | 92,546 | 36,573 |
| ENCSR986YWZ, inferior parietal cortex | 258,624 | 83,842 |
| ENCSR257CIZ, kidney tubule cells with cisplatin | 182,667 | 111,837 |
| ENCSR000EOI, fibroblasts of the periodontal ligament, replicate 1 | 241,173 | 148,585 |
| ENCSR000EOI, fibroblasts of the periodontal ligament, replicate 2 | 110,542 | 52,212 |
| ENCSR754LIN, H9 stem cells in G1, replicate 1 | 198,921 | 89,245 |
| ENCSR754LIN, H9 stem cells in G1, replicate 2 | 219,290 | 81,257 |
| ENCSR435NHO, face of an embryo, replicate 1 | 130,109 | 38,009 |
| ENCSR435NHO, face of an embryo, replicate 2 | 114,659 | 32,949 |
| ENCSR859CZM, occipital lobe of the brain | 242,309 | 114,134 |
| ENCSR785BDQ, podocytes of a child, replicate 1 | 157,661 | 117,737 |
| ENCSR785BDQ, podocytes of a child, replicate 3 | 162,179 | 97,625 |
| ENCSR382JUJ, superior temporal gyrus of the brain | 292,127 | 101,563 |
| ENCSR207TUX, stem cells of the amnion | 198,937 | 128,344 |
| ENCSR136KEL, epithelial cells of the kidney's filters, replicate 1 | 150,481 | 81,860 |
| ENCSR136KEL, replicate 2 | 253,840 | 154,309 |
| ENCSR978QUT, testis | 494,532 | 5,766 |

- **A peak with a lower q-value is not proven false.** In samples of normal depth many of them come back in the second replicate, see [VALIDATION.md](VALIDATION.md). For deep and weak samples this is open: twelve of the experiments have two deep replicates, and part 3, which holds seven of them, was brought forward for this.
- **The first two of these twelve: weak peaks come back in the second replicate far more often than by chance.** Share of the peaks of one replicate that overlap a peak of the other, in brackets the same peaks moved by 100,000 bases:

| Our q-value | ENCSR754LIN, H9 stem cells | ENCSR435NHO, face of two embryos |
|---|---|---|
| 3 to 5 | 33 and 26 % (5 %) | 23 and 35 % (3 %) |
| 5 to 10 | 50 and 46 % (5 %) | 39 and 52 % (3 to 4 %) |
| 10 to 20 | 74 and 77 % (6 %) | 67 and 78 % (4 %) |
| 20 to 50 | 92 and 96 % (7 %) | 92 and 96 % (4 to 5 %) |

  This is a little less than in the samples of normal depth in [VALIDATION.md](VALIDATION.md). **It does not answer the question yet:** these two have many reads, but their enrichment is 5.9 to 12.5 and we have 91 to 99 % of ENCODE's strict peaks. The weakly enriched tissues, such as the right atrium, are another case. In ENCSR435NHO 57 and 73 % of the reads are copies, so only 36 and 38 million fragments are left.

- **ENCSR207TUX and ENCSR136KEL are worth using (1 January).** All of our 1,000 strongest peaks are ENCODE's in each of the three libraries.
- **The two replicates of ENCSR136KEL are unequal; they are cells of two men, of 43 and 62 years.** Nearly all peaks of replicate 1 are in replicate 2, but many of replicate 2 are not in replicate 1. Of its peaks with a q-value of 20 to 50 only 50 % come back (5 % by chance), and of those of 10 to 20 only 24 % (4 %); the other way round it is 97 and 92 %. In replicate 2 we have 94 % of ENCODE's strict peaks, and 64 % of ours are in that set. Whether the men or the libraries differ is not known. Use the peaks that both replicates have.

## 2026-12-27 — RAMPAGE batches 6, 7 and 8 (R24), 42 libraries: good, no wrong organ; a trace of pancreas in two samples of fat from the same lane

Jobs 7045975, 7045977 and 7045979, `ends` at `0a7cd53`, 11, 9 and 11 experiments, 1 h 37 min, 1 h 34 min and 1 h 34 min, 20 to 32 GB of memory. `linker_left` is 0 in all. The two shares in one place cannot be compared, [corrected on 27 December](#rampage-correction).

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|
| ENCSR171YRA, replicate 1 | endometrial microvascular endothelial cells | 36.2 M | 96.5 % | 92.5 % | 87 % | 1.3 % | 92 % | 0.72 |
| ENCSR171YRA, replicate 2 | endometrial microvascular endothelial cells | 36.4 M | 96.2 % | 92.7 % | 87 % | 3.6 % | 91 % | 0.72 |
| ENCSR176WZV, replicate 1 | omental fat pad | 46.1 M | 95.8 % | 92.8 % | 68 % | 8.5 % | 81 % |  |
| ENCSR177YJM, replicate 1 | cardiac ventricle fibroblast | 33.6 M | 96.9 % | 93.8 % | 66 % | 1.4 % | 89 % | 0.41 |
| ENCSR177YJM, replicate 2 | cardiac ventricle fibroblast | 24.1 M | 97.2 % | 93.6 % | 67 % | 7.1 % | 99 % | 0.41 |
| ENCSR187NWZ, replicate 1 | myotube | 41.6 M | 96.3 % | 92.0 % | 81 % | 7.8 % | 98 % |  |
| ENCSR199XGY, replicate 1 | Peyer's patch | 37.8 M | 95.1 % | 92.3 % | 41 % | 23.5 % | 86 % |  |
| ENCSR201ARN, replicate 1 | esophagus squamous epithelium | 39.8 M | 96.3 % | 92.2 % | 63 % | 7.1 % | 86 % |  |
| ENCSR208AWA, replicate 1 | A172 | 27.0 M | 95.9 % | 91.7 % | 88 % | 0.7 % | 92 % | 0.64 |
| ENCSR208AWA, replicate 2 | A172 | 35.3 M | 95.7 % | 91.5 % | 86 % | 4.1 % | 92 % | 0.64 |
| ENCSR219EAT, replicate 1 | vagina | 47.2 M | 93.2 % | 90.2 % | 40 % | 8.4 % | 69 % |  |
| ENCSR226BLJ, replicate 1 | heart left ventricle | 45.4 M | 97.7 % | 93.3 % | 47 % | 39.6 % | 86 % |  |
| ENCSR236PTD, replicate 1 | spleen | 33.5 M | 94.8 % | 91.0 % | 54 % | 11.9 % | 74 % |  |
| ENCSR239ZQA, replicate 1 | NCI-H460 | 30.7 M | 94.3 % | 91.6 % | 76 % | 1.9 % | 74 % | 0.70 |
| ENCSR239ZQA, replicate 2 | NCI-H460 | 20.8 M | 94.6 % | 91.9 % | 68 % | 11.1 % | 87 % | 0.70 |
| ENCSR251EJL, replicate 1 | lower leg skin | 53.0 M | 94.6 % | 91.8 % | 63 % | 3.6 % | 93 % |  |
| ENCSR260RBO, replicate 1 | thyroid gland | 95.4 M | 97.5 % | 92.6 % | 86 % | 1.9 % | 95 % |  |
| ENCSR285LDX, replicate 1 | liver | 39.6 M | 64.5 % | 54.5 % | 92 % | 0.2 % | 83 % |  |
| ENCSR290RXI, replicate 1 | myometrial cell | 31.4 M | 96.4 % | 90.6 % | 88 % | 0.9 % | 85 % | 0.80 |
| ENCSR290RXI, replicate 2 | myometrial cell | 40.6 M | 96.1 % | 91.5 % | 89 % | 2.5 % | 88 % | 0.80 |
| ENCSR295GUQ, replicate 1 | HT-29 | 25.8 M | 91.2 % | 88.1 % | 76 % | 5.7 % | 98 % | 0.25 |
| ENCSR295GUQ, replicate 2 | HT-29 | 24.4 M | 89.9 % | 88.3 % | 70 % | 12.1 % | 95 % | 0.25 |
| ENCSR297QGC, replicate 1 | transverse colon | 47.9 M | 90.1 % | 84.8 % | 39 % | 25.5 % | 89 % |  |
| ENCSR315BZA, replicate 1 | gastroesophageal sphincter | 32.7 M | 95.2 % | 91.5 % | 62 % | 10.4 % | 88 % |  |
| ENCSR321NPB, replicate 1 | sigmoid colon | 35.2 M | 93.6 % | 88.8 % | 75 % | 3.5 % | 86 % |  |
| ENCSR329YVA, replicate 1 | spleen | 41.8 M | 95.4 % | 91.6 % | 64 % | 8.3 % | 85 % |  |
| ENCSR337VPD, replicate 1 | smooth muscle cell | 31.2 M | 96.8 % | 91.3 % | 70 % | 2.2 % | 77 % | 0.79 |
| ENCSR337VPD, replicate 2 | smooth muscle cell | 38.0 M | 96.4 % | 91.1 % | 72 % | 5.9 % | 89 % | 0.79 |
| ENCSR348DYP, replicate 1 | HT1080 | 26.8 M | 93.0 % | 89.8 % | 90 % | 0.3 % | 91 % |  |
| ENCSR352ANU, replicate 1 | HT1080 | 18.6 M | 94.6 % | 90.2 % | 78 % | 0.4 % | 89 % | 0.36 |
| ENCSR352ANU, replicate 2 | HT1080 | 15.7 M | 91.0 % | 86.7 % | 79 % | 1.1 % | 96 % | 0.36 |
| ENCSR356VOK, replicate 1 | mesangial cell | 51.8 M | 96.9 % | 91.7 % | 82 % | 1.6 % | 92 % |  |
| ENCSR366BLN, replicate 1 | body of pancreas | 41.8 M | 95.3 % | 90.1 % | 75 % | 2.1 % | 88 % |  |
| ENCSR376IXU, replicate 1 | epithelial cell of alveolus of lung | 32.0 M | 95.8 % | 92.1 % | 76 % | 1.8 % | 84 % | 0.70 |
| ENCSR376IXU, replicate 2 | epithelial cell of alveolus of lung | 33.8 M | 96.0 % | 92.0 % | 84 % | 4.9 % | 88 % | 0.70 |
| ENCSR410OSB, replicate 1 | GM23338 | 32.4 M | 94.8 % | 88.5 % | 64 % | 0.6 % | 76 % | 0.57 |
| ENCSR410OSB, replicate 2 | GM23338 | 18.5 M | 95.1 % | 88.8 % | 56 % | 3.5 % | 91 % | 0.57 |
| ENCSR419MZM, replicate 1 | subcutaneous adipose tissue | 39.1 M | 96.0 % | 92.7 % | 66 % | 12.4 % | 83 % |  |
| ENCSR419VNG, replicate 1 | pericardium fibroblast | 38.8 M | 94.3 % | 89.8 % | 85 % | 2.3 % | 87 % | 0.68 |
| ENCSR419VNG, replicate 2 | pericardium fibroblast | 32.6 M | 94.4 % | 90.8 % | 84 % | 6.5 % | 91 % | 0.68 |
| ENCSR454ZQB, replicate 1 | esophagus muscularis mucosa | 32.4 M | 95.0 % | 90.0 % | 69 % | 5.7 % | 84 % |  |
| ENCSR458JVO, replicate 1 | gastrocnemius medialis | 37.4 M | 98.2 % | 92.6 % | 51 % | 31.7 % | 77 % |  |

- **No library shows a gene of a wrong organ in a large amount,** and none comes from the flowcell D2H2TACXX, on which four libraries of batches 1 to 3 probably hold stomach.
- **A trace of pancreas in two samples of fat.** The pancreas gene PRSS1 has 126 per million counted ends in subcutaneous fat (ENCSR419MZM) and 41 in the omental fat pad (ENCSR176WZV); the pancreas (ENCSR366BLN) has 56,915. All three were sequenced in the same lane, C96R5ACXX lane 2, so a few reads with a wrongly read barcode are a likely reason. This was not tested. It is too little to matter for the strong starts.
- The calf muscle ENCSR458JVO has 292 per million of the heart gene MYH6, about as much as the heart itself (277). It does not have the heart gene NPPA, and another calf muscle, ENCSR024MNP, has 67. So this is probably not heart tissue.
- **Four of the eleven experiments with two replicates agree badly (under 0.6):** HT-29 (0.25), HT1080 in ENCSR352ANU (0.36), fibroblasts of the heart ventricle (0.41) and GM23338 (0.57). In the first three, one replicate has 96 to 99 % copies; in the seven that agree well, no replicate has more than 92 %. This is the same pattern as in batches 4 and 5. GM23338 is different, with 76 and 91 % copies; its cause is not known.
- **Many ribosomal reads** in the heart (39.6 %), the calf muscle ENCSR458JVO (31.7 %), the transverse colon (25.5 %) and Peyer's patch (23.5 %). The liver has the fewest reads in one place, 64.5 %, at ENCODE too (54.5 %).

## 2026-12-27 — RAMPAGE batches 4 and 5 (R24), 30 libraries: good, no wrong organ; replicates with almost only copies agree badly

Jobs 7045971 and 7045973, `ends` at `0a7cd53`, 11 and 10 experiments, 1 h 42 min and 1 h 29 min, 22 GB of memory each. `linker_left` is 0 in all. The two shares in one place cannot be compared, [corrected on 27 December](#rampage-correction).

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|
| ENCSR007RIV, replicate 1 | SK-MEL-5 | 29.3 M | 87.1 % | 83.1 % | 87 % | 3.6 % | 80 % | 0.81 |
| ENCSR007RIV, replicate 2 | SK-MEL-5 | 30.5 M | 81.0 % | 77.6 % | 83 % | 7.3 % | 84 % | 0.81 |
| ENCSR022PAU, replicate 1 | HT1080 | 21.9 M | 95.1 % | 90.7 % | 91 % | 1.1 % | 82 % | 0.76 |
| ENCSR022PAU, replicate 2 | HT1080 | 39.6 M | 94.1 % | 89.8 % | 89 % | 3.2 % | 89 % | 0.76 |
| ENCSR022VBF, replicate 1 | H7 | 40.6 M | 95.4 % | 91.4 % | 89 % | 0.4 % | 93 % |  |
| ENCSR024MNP, replicate 1 | gastrocnemius medialis | 38.4 M | 97.0 % | 92.9 % | 70 % | 15.4 % | 87 % |  |
| ENCSR026WQO, replicate 1 | suprapubic skin | 41.5 M | 94.3 % | 90.6 % | 60 % | 7.5 % | 97 % |  |
| ENCSR028GEI, replicate 1 | gastroesophageal sphincter | 40.7 M | 96.7 % | 91.7 % | 79 % | 3.4 % | 88 % |  |
| ENCSR030CKH, replicate 1 | lower leg skin | 37.3 M | 94.2 % | 91.1 % | 50 % | 2.3 % | 80 % |  |
| ENCSR035MAJ, replicate 1 | sigmoid colon | 43.9 M | 93.5 % | 84.1 % | 57 % | 4.1 % | 86 % |  |
| ENCSR053ZMS, replicate 1 | subcutaneous adipose tissue | 43.0 M | 95.3 % | 91.9 % | 67 % | 4.4 % | 89 % |  |
| ENCSR054RIR, replicate 1 | SK-MEL-5 | 30.4 M | 94.7 % | 88.7 % | 86 % | 3.8 % | 86 % | 0.74 |
| ENCSR054RIR, replicate 2 | SK-MEL-5 | 31.4 M | 94.5 % | 89.5 % | 77 % | 12.3 % | 89 % | 0.74 |
| ENCSR069LRO, replicate 1 | thyroid gland | 55.1 M | 97.3 % | 92.6 % | 63 % | 12.5 % | 79 % |  |
| ENCSR080XAB, replicate 1 | A375 | 29.5 M | 91.7 % | 86.9 % | 78 % | 2.8 % | 96 % | 0.27 |
| ENCSR080XAB, replicate 2 | A375 | 24.8 M | 90.8 % | 86.1 % | 69 % | 10.6 % | 99 % | 0.27 |
| ENCSR081NTK, replicate 1 | stomach | 50.6 M | 90.3 % | 83.2 % | 51 % | 6.1 % | 93 % |  |
| ENCSR093UPQ, replicate 1 | NCI-H460 | 23.8 M | 95.1 % | 89.8 % | 89 % | 1.7 % | 89 % | 0.68 |
| ENCSR093UPQ, replicate 2 | NCI-H460 | 32.6 M | 95.2 % | 90.0 % | 85 % | 6.1 % | 83 % | 0.68 |
| ENCSR099FOD, replicate 1 | upper lobe of left lung | 50.3 M | 93.5 % | 88.5 % | 39 % | 7.5 % | 87 % |  |
| ENCSR100NLN, replicate 1 | kidney epithelial cell | 26.7 M | 96.5 % | 92.9 % | 79 % | 2.5 % | 79 % | 0.79 |
| ENCSR100NLN, replicate 2 | kidney epithelial cell | 32.1 M | 96.5 % | 92.8 % | 77 % | 8.5 % | 84 % | 0.79 |
| ENCSR102OEK, replicate 1 | esophagus squamous epithelium | 35.9 M | 92.9 % | 89.6 % | 75 % | 2.2 % | 71 % |  |
| ENCSR104PJD, replicate 1 | RPMI7951 | 33.3 M | 97.1 % | 93.0 % | 92 % | 0.4 % | 97 % | 0.47 |
| ENCSR104PJD, replicate 2 | RPMI7951 | 25.4 M | 96.0 % | 90.0 % | 86 % | 4.1 % | 98 % | 0.47 |
| ENCSR108KHH, replicate 1 | SJSA1 | 12.1 M | 94.8 % | 76.7 % | 84 % | 0.9 % | 83 % | 0.53 |
| ENCSR108KHH, replicate 2 | SJSA1 | 11.6 M | 94.4 % | 77.1 % | 83 % | 4.5 % | 90 % | 0.53 |
| ENCSR161GPD, replicate 1 | esophagus squamous epithelium | 40.7 M | 95.5 % | 92.2 % | 73 % | 3.5 % | 77 % |  |
| ENCSR166TEB, replicate 1 | hair follicular keratinocyte | 26.4 M | 94.2 % | 90.8 % | 90 % | 1.3 % | 95 % | 0.46 |
| ENCSR166TEB, replicate 2 | hair follicular keratinocyte | 25.1 M | 90.6 % | 81.8 % | 84 % | 4.9 % | 98 % | 0.46 |

- **No library shows a gene of a wrong organ in a large amount,** and none comes from the flowcell D2H2TACXX, on which four libraries of batches 1 to 3 probably hold stomach. No library of batch 6 comes from it either (barcodes read from the first 100,000 reads). The skin of the lower leg (ENCSR030CKH) has a trace of the thyroid gene TG, 206 per million counted ends; the thyroid gland has 30,567.
- **SK-MEL-5 was measured in two experiments, and they agree with each other (0.77 and 0.79) as well as their own replicates do (0.81 and 0.74).**
- **Four of the nine experiments with two replicates agree badly (under 0.6).** In three of them 95 to 99 % of the reads are copies: A375 (0.27), RPMI7951 (0.47) and the keratinocytes (0.46). The fourth, SJSA1 (0.53), has only 12 M ends in each. In the five that agree well, 79 to 89 % are copies. So few different molecules are a likely reason, but this was not tested, and such a library can still show the strong starts.

## 2026-12-27 — RAMPAGE batch 3 (R24), 17 libraries: the signal of stomach genes in the temporal lobe too, as expected

Job 7045969, `ends` at `0a7cd53`, 10 experiments, 1 h 42 min, 22 GB of memory. `linker_left` is 0 in all. The two shares in one place cannot be compared, [corrected on 27 December](#rampage-correction).

| Library | Tissue or cells | Ends counted | In one place: ours | ENCODE's | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|
| ENCSR000AGV, replicate 1 | spinal cord | 23.5 M | 93.0 % | 84.9 % | 69 % | 4.7 % | 76 % | 0.68 |
| ENCSR000AGV, replicate 2 | spinal cord | 29.1 M | 92.8 % | 85.1 % | 55 % | 15.6 % | 76 % | 0.68 |
| ENCSR000AGW, replicate 1 | stomach | 38.2 M | 93.7 % | 91.1 % | 57 % | 4.7 % | 70 % | 0.75 |
| ENCSR000AGW, replicate 2 | stomach | 37.1 M | 93.6 % | 91.8 % | 40 % | 11.2 % | 64 % | 0.75 |
| ENCSR000AGX, replicate 1 | temporal lobe | 33.8 M | 94.4 % | 85.4 % | 72 % | 2.8 % | 86 % | 0.47 |
| ENCSR000AGX, replicate 2 | temporal lobe | 19.4 M | 93.1 % | 80.3 % | 57 % | 8.9 % | 85 % | 0.47 |
| ENCSR000AGY, replicate 1 | thyroid gland | 25.4 M | 91.4 % | 89.2 % | 68 % | 4.8 % | 72 % | 0.57 |
| ENCSR000AGY, replicate 2 | thyroid gland | 25.2 M | 92.8 % | 91.5 % | 67 % | 14.7 % | 77 % | 0.57 |
| ENCSR000AGZ, replicate 1 | tongue | 23.1 M | 93.0 % | 89.8 % | 84 % | 4.2 % | 83 % | 0.51 |
| ENCSR000AGZ, replicate 2 | tongue | 19.7 M | 89.7 % | 88.2 % | 50 % | 16.2 % | 87 % | 0.51 |
| ENCSR000AHA, replicate 1 | umbilical cord | 24.0 M | 87.7 % | 87.9 % | 46 % | 4.1 % | 83 % | 0.37 |
| ENCSR000AHA, replicate 2 | umbilical cord | 18.8 M | 92.1 % | 88.9 % | 63 % | 4.7 % | 91 % | 0.37 |
| ENCSR000AHB, replicate 1 | uterus | 44.5 M | 93.7 % | 89.9 % | 61 % | 3.8 % | 95 % | 0.26 |
| ENCSR000AHB, replicate 2 | uterus | 38.3 M | 94.6 % | 91.1 % | 61 % | 11.5 % | 96 % | 0.26 |
| ENCSR000AHC, replicate 1 | camera-type eye | 44.6 M | 90.2 % | 86.1 % | 40 % | 2.6 % | 90 % |  |
| ENCSR002MPN, replicate 1 | LHCN-M2 | 32.4 M | 94.1 % | 90.1 % | 88 % | 0.8 % | 98 % |  |
| ENCSR004UBM, replicate 1 | upper lobe of left lung | 48.6 M | 93.0 % | 87.1 % | 46 % | 15.7 % | 88 % |  |

**Do not use replicate 1 of the temporal lobe, ENCSR000AGX: it probably also holds stomach** ([how this was counted](#stomach-counts)). This was written down before its result, from its barcode `AGCCTA` and its flowcell D2H2TACXX. Signal per million counted ends:

| Gene of the stomach | Temporal lobe 1 | Temporal lobe 2 | Stomach 1 (ENCSR000AGW) | Stomach 2 (ENCSR000AGW) |
|---|---|---|---|---|
| TFF2 | **3,230** | under 20 | 11,345 | 2,129 |
| GKN1 | **2,869** | under 20 | 7,725 | 2,811 |
| LIPF | **2,679** | under 20 | 4,130 | 2,555 |

- Over the whole of chromosome 1 it is more like the stomach (0.57) than like its own replicate 2 (0.47).
- **The barcode and the flowcell together are the sign, neither alone.** The other three libraries that we have from its lane have other barcodes and no stomach. Tongue 1, umbilical cord 1 and the eye have `AGCCTA` on other flowcells and no stomach. So in batches 1 to 3 all four libraries with both have the signal of the stomach genes: cerebellum, frontal cortex, skin and temporal lobe, always replicate 1.
- **Replicate 2 of the temporal lobe can be used:** 19.4 M ends, none of the three genes, and genes of the brain (NEUROD1, SNAP25, GFAP).
- **How much stomach is in them cannot be told well from these three genes.** Beside stomach 1, the cerebellum has 21 to 38 % of the signal and the temporal lobe 28 to 65 %; beside stomach 2, they have 61 to 112 % and 102 to 152 %. The two stomachs differ too much from each other. It is probably a large part, not a trace.
- **Muscle in replicate 2 of the thyroid gland** (ENCSR000AGY; CKM 4,042 and ACTA1 1,846, in replicate 1 105 and 61). As in batch 2, muscle cut out beside the organ would explain it, and so would a mix-up.
- Five of the seven experiments with two replicates agree badly (under 0.6): temporal lobe, thyroid gland, tongue, umbilical cord and uterus. The uterus (0.26) and the umbilical cord (0.37) are the worst, and the genes looked at show no wrong organ in them. The reason is not known.

## 2026-12-26 — RAMPAGE batch 2 (R24), 18 libraries of tissues: the signal of stomach genes in two more libraries, always the same barcode on the same flowcell

Job 7045967, `ends` at `0a7cd53`, 9 experiments, 1 h 34 min, 21 GB of memory. The first runs with the changed steps of the lead. `linker_left` is 0 in all. The two shares in one place cannot be compared, [corrected on 27 December](#rampage-correction).

| Library | Tissue | Ends counted | In one place: ours | ENCODE's | Within 50 bases of an annotated start | Ribosomal | Copies | Replicates agree |
|---|---|---|---|---|---|---|---|---|
| ENCSR000AGM, replicate 1 | frontal cortex | 32.9 M | 94.7 % | 84.7 % | 74 % | 2.5 % | 78 % | 0.39 |
| ENCSR000AGM, replicate 2 | frontal cortex | 5.0 M | 84.5 % | 76.2 % | 71 % | 9.3 % | 79 % | 0.39 |
| ENCSR000AGN, replicate 1 | heart | 28.4 M | 94.4 % | 92.5 % | 66 % | 11.1 % | 72 % | 0.72 |
| ENCSR000AGN, replicate 2 | heart | 31.4 M | 94.1 % | 92.7 % | 54 % | 18.4 % | 73 % | 0.72 |
| ENCSR000AGO, replicate 1 | metanephros | 40.3 M | 93.5 % | 91.8 % | 56 % | 2.9 % | 64 % | 0.59 |
| ENCSR000AGO, replicate 2 | metanephros | 17.5 M | 91.6 % | 90.0 % | 51 % | 17.2 % | 84 % | 0.59 |
| ENCSR000AGP, replicate 1 | liver | 34.4 M | 91.8 % | 88.6 % | 69 % | 2.4 % | 74 % | 0.72 |
| ENCSR000AGP, replicate 2 | liver | 28.5 M | 87.9 % | 86.0 % | 72 % | 5.9 % | 78 % | 0.72 |
| ENCSR000AGQ, replicate 1 | lung | 21.5 M | 92.5 % | 89.2 % | 80 % | 2.3 % | 83 % | 0.43 |
| ENCSR000AGQ, replicate 2 | lung | 18.9 M | 93.7 % | 91.4 % | 45 % | 11.5 % | 88 % | 0.43 |
| ENCSR000AGR, replicate 1 | occipital lobe | 24.2 M | 94.0 % | 89.9 % | 72 % | 2.1 % | 70 % | 0.71 |
| ENCSR000AGR, replicate 2 | occipital lobe | 28.8 M | 93.7 % | 90.6 % | 65 % | 7.0 % | 75 % | 0.71 |
| ENCSR000AGS, replicate 1 | parietal lobe | 28.0 M | 95.1 % | 91.6 % | 45 % | 0.9 % | 69 % | 0.43 |
| ENCSR000AGS, replicate 2 | parietal lobe | 25.1 M | 94.5 % | 82.7 % | 59 % | 7.3 % | 93 % | 0.43 |
| ENCSR000AGT, replicate 1 | skeletal muscle tissue | 26.6 M | 93.1 % | 84.5 % | 78 % | 3.5 % | 84 % | 0.57 |
| ENCSR000AGT, replicate 2 | skeletal muscle tissue | 23.6 M | 90.4 % | 83.3 % | 70 % | 13.2 % | 90 % | 0.57 |
| ENCSR000AGU, replicate 1 | skin of body | 43.8 M | 93.5 % | 85.3 % | 68 % | 2.3 % | 87 % | 0.28 |
| ENCSR000AGU, replicate 2 | skin of body | 13.2 M | 85.9 % | 80.3 % | 46 % | 12.5 % | 91 % | 0.28 |

**Three libraries of this laboratory now probably hold stomach: cerebellum (ENCSR000AGK), frontal cortex (ENCSR000AGM) and skin (ENCSR000AGU), each time replicate 1** ([how this was counted](#stomach-counts)). Signal per million counted ends:

| Gene of the stomach | Cerebellum 1 | Frontal cortex 1 | Skin 1 | Highest in the other 25 libraries of batches 1 and 2 |
|---|---|---|---|---|
| TFF2 | 2,391 | 2,101 | 3,959 | under 20 |
| GKN1 | 1,721 | 1,470 | 2,959 | under 20 |
| LIPF | 1,556 | 1,350 | 2,694 | under 20 |

- **What the three share is the barcode `AGCCTA` and the flowcell D2H2TACXX,** in three different lanes, 3, 6 and 4. The nine other libraries of these lanes have other barcodes and no stomach. The four libraries with `AGCCTA` on other flowcells (K562, metanephros, lung, parietal lobe) have none either.
- So the stomach, if it is that, probably came in before the sequencing, with what was used for this barcode in that round of work. How is not known.
- **Expected before its result:** the temporal lobe, ENCSR000AGX, replicate 1, has the same barcode and the same flowcell (lane 5). It should have the same signal. **It does**, see batch 3.
- **KronGenome uses replicate 1 of the frontal cortex, the skin and the temporal lobe.** Replicate 2 of each has none of these genes, but in the frontal cortex it has only 5.0 M ends.
- **Muscle in two replicates 2:** the metanephros (ENCSR000AGO; ACTA1 1,855, in its replicate 1 under 20) and the skin (2,404). Muscle beside the organ, cut out with it, would explain this as well as a mix-up; nothing decides between them. KronGenome uses replicate 2 of the metanephros.
- Six of the nine experiments have replicates that agree badly (under 0.6) or less well than with another tissue. Mixed tissue explains some; the others, such as the lung (0.43) and the parietal lobe (0.43), show no gene of a wrong organ. Donors of different ages and many copies are possible reasons, not tested.

## 2026-12-26 — the first five of 155 RAMPAGE experiments (R24): good, but one replicate of the cerebellum probably also holds stomach

Job 7045240, `ends` at `c362a20`, 16 cores, ten libraries in 62 min, 37 GB of memory at most, 25 GB on disk. The reads (50 GB) came in 16 min, job 7044703, checksums right. Pairs of 101 bases; `auto` cuts 9 and 15 bases, and in 94 to 99 % of the first 100,000 reads of each file bases 7 to 9 are the expected `GGG`.

| Library | Cells or tissue | Ends counted | In one place: ours | ENCODE's | Within 50 bases of an annotated start | On the right strand there | Ribosomal | Replicates agree |
|---|---|---|---|---|---|---|---|---|
| ENCSR000AEI, replicate 1 | GM12878 | 29.4 M | 87.4 % | 84.3 % | 93.0 % | 94.7 % | 0.0 % | 0.83 |
| ENCSR000AEI, replicate 2 | GM12878 | 32.5 M | 82.5 % | 80.1 % | 92.0 % | 95.2 % | 0.1 % |  |
| ENCSR000AER, replicate 1 | K562 | 24.6 M | 87.8 % | 84.7 % | 93.9 % | 93.5 % | 0.0 % | 0.83 |
| ENCSR000AER, replicate 2 | K562 | 22.7 M | 85.9 % | 81.1 % | 92.0 % | 93.7 % | 0.1 % |  |
| ENCSR000AGJ, replicate 1 | urinary bladder | 30.0 M | 94.2 % | 86.6 % | 59.4 % | 94.5 % | 3.3 % | 0.71 |
| ENCSR000AGJ, replicate 2 | urinary bladder | 30.5 M | 92.2 % | 86.2 % | 50.1 % | 95.7 % | 9.3 % |  |
| ENCSR000AGK, replicate 1 | cerebellum | 31.6 M | 94.1 % | 84.3 % | 68.9 % | 94.9 % | 3.1 % | **0.45** |
| ENCSR000AGK, replicate 2 | cerebellum | 18.6 M | 93.5 % | 78.0 % | 57.0 % | 94.6 % | 6.1 % |  |
| ENCSR000AGL, replicate 1 | diencephalon | 37.0 M | 94.5 % | 81.2 % | 67.4 % | 94.5 % | 5.3 % | 0.82 |
| ENCSR000AGL, replicate 2 | diencephalon | 35.7 M | 93.6 % | 83.2 % | 65.8 % | 94.9 % | 11.4 % |  |

"Replicates agree" is the rank correlation in windows of 100 bases on chromosome 1.

- **`linker_left` is 0 in all ten.** ENCODE counts its share in one place before trimming and we after it, so the two cannot be compared, [corrected on 27 December](#rampage-correction).
- **The control fits:** ENCSR000AER, replicate 1, gives the same numbers as the lead's earlier run, to the read (25,206,220 pairs, 24,588,187 ends).
- **Do not use replicate 1 of ENCSR000AGK as cerebellum: it probably also holds stomach.** Signal at genes, per million counted ends:

| Gene | Known from | Cerebellum, replicate 1 | Cerebellum, replicate 2 | Diencephalon | Bladder |
|---|---|---|---|---|---|
| NEUROD1 | cerebellum | 725 | 665 | 5 and 4 | 0 |
| ZIC1 | cerebellum | 346 | 338 | 141 and 73 | 0 and 2 |
| TFF2 | stomach | **2,391** | 0 | 0 | 0 |
| GKN1 | stomach | **1,721** | 0 | 0 | 0 and 1 |
| LIPF | stomach | **1,556** | 0 | 0 and 1 | 0 |

  - <a id="stomach-counts"></a>**How the signal at a gene is counted, here and in batches 2 to 8:** all RNA starts from the first to the last base of the gene in Ensembl 116 and 500 bases on each side, on the strand of the gene, from the tracks of the reads with one place (`*.unique.plus.bw`, `*.unique.minus.bw`).
    The sum is divided by the column `counted` of `quality.tsv`, all starts in the tracks with one place and with several, and multiplied by a million. "Under 20" is only the limit of the list for batches; in the second replicates of the four libraries the values are 0 to 3.
    Counted again on 27 December, all numbers of the four libraries came out the same. Without the 500 bases TFF2 is about 6 % lower and the other two genes up to 2 %; both strands together, or adding the reads with several places, changes less than 0.3 %.
  - **Stomach is the likely explanation, not a proven one.** For it speak three genes that are typical of the stomach, always together, and on chromosome 1 the temporal lobe is more like the stomach than like its own second replicate. No test of the tissue itself is possible from these files.
  - The other five tissue samples of the same run have almost nothing at these stomach genes, so our steps are not the cause; the two cell lines were not looked at. The lead found the same in ENCODE's own files: replicate 1 has signal at all three stomach genes, replicate 2 has none. The two files that KronGenome uses are from replicate 2.
  - The file has only one barcode, so the two tissues cannot be separated. How large the part of the stomach is could not be measured well, see batch 3.
  - Replicate 2 shows none of this and can be used.
- **None of ENCODE's RAMPAGE tracks is nearly empty:** over all 225 libraries of the 155 experiments, its share in one place is 55 to 94 %, the median 90 %. The lowest is the liver ENCSR285LDX.
- **Tissues have fewer starts at annotated genes than cell lines,** 50 to 69 % beside 92 to 94 %, and more ribosomal RNA. Whether these are real unknown starts or RNA that was broken was not looked into.

**The other 150 experiments, 209 libraries, 1.35 TB of reads,** are submitted as batches 2 to 16, `ends` at `0a7cd53`: downloads 7045966 to 7045994, runs 7045967 to 7045995, two downloads at a time.

## 2026-12-26 — `dna` on PGA6 of Genom Austria (R17): finished and plausible, but its depth is only 17.5, no truth set

<a id="pga6"></a>
Job 7041451, commit `f59c57a`, 16 cores, 7 h 49 min, 114 GB of memory, 46 GB on disk. The input is a BAM file on another reference (b37 with decoy), 602 million reads of 151 bases, aligned again on `human`. All steps ran without a stop.

| | PGA6 |
|---|---|
| Copies among the reads | **23.8 %** (the short look before said 22 %) |
| Mean depth | **17.5**; 38 % of the bases have 20 or more |
| Aligned | 99.3 % |
| Copies of X and Y | 1.93 and 0.01; XX, the sheet names no sex |
| Reads lost where A and T are frequent (`at_dropout`) | 1.4 %, normal |
| Structural variants, whole genome | 12,450 |
| Chromosome 20: single bases, insertions and deletions | 87,893 and 16,804 |
| Chromosome 20: transitions per transversion; two different alleles per two equal ones | 2.10; 1.92 |

- **Starting from a BAM file on another reference works.** The numbers of single bases and their kinds are like those of the UK genomes.
- **The depth is low because of the library, not our steps:** the reads would give about 31, but almost a quarter are copies, and others are left out for low quality of the bases or of the alignment.
- It has fewer insertions and deletions (UK genomes with reads of 150 bases: 18,676 to 22,379) and structural variants (16,447 to 17,922). Half the depth is a likely reason, but it was not tested. Do not compare these counts with the deeper genomes.
- The qualities of the bases were changed by GATK before, and the original ones are not in the file. What this does to the calls is not known.

## 2026-12-26 — `dna` on HG005 and HG007 against the truth set: HG005 is good, HG007 misses more because its library has few reads where the DNA is rich in A and T

Commit `25e41d2`, 16 cores each, Google's public reads without PCR at a depth of about 30, 151 bases. Compared with the truth set 4.2.1 of Genome in a Bottle, whole genome without X and Y. HG006, the third of this family, is in the entry of 27 December. **Expected before its result, by the lead:** its reads are the most uneven of all (`at_dropout` 11.0), so it should miss at least as many insertions and deletions as HG007, about 2 %; how well the child fits its parents follows after it.
DeepVariant was trained on several of these people, so these scores can be better than for a new person.

| | HG005 | HG007 |
|---|---|---|
| Job, time, memory | 7041774, 5 h 54 min, 92 GB | 7041776, 5 h 52 min, 96 GB |
| Mean depth | 27.4 | 27.4 |
| Aligned | 99.87 % | 99.48 % |
| Copies of X and Y | 0.98 and 0.92 | 1.90 and 0 |
| Structural variants | 16,974 | 16,365 |
| Comparison, jobs | 7045103, 7045104 | 7045238, 7045239 |
| **Single bases, F1** | **0.9958** | **0.9939** |
| missed, false | 22,155 and 5,078 of 3,275,631 | 32,078 and 7,573 of 3,284,462 |
| **Insertions and deletions, F1** | **0.9954** | **0.9874** |
| missed, false | 2,884 and 998 of 416,776 | 8,540 and 2,265 of 430,326 |
| Chromosome 20 alone, F1 of both kinds | 0.9979 and 0.9965 | 0.9974 and 0.9940 |

- **HG007 misses three times as many insertions and deletions as HG005, and the reason is the library, not the pipeline.** The mean depth is the same, but its reads are spread unevenly:

| | HG005 | HG007 |
|---|---|---|
| Reads lost where A and T are frequent (`at_dropout`; HG003 and HG004 have 1.1) | 1.9 % | **8.6 %** |
| Depth where 25 % of the bases are G or C, 1 is the mean | 0.95 | **0.53** |
| Depth where 20 % are | 1.03 | **0.38** |
| Median depth at insertions and deletions that we missed, sample of chromosome 4 | 19 (62 places) | **5** (283 places) |
| Median depth at those that we found, the same sample | 30 (398 places) | 26 (395 places) |

- The misses are on all chromosomes and of all lengths, so no part of the run failed. The most are on chromosome 4 (2.6 %) and 13 (2.6 %), the fewest on 20 (1.0 %) and 19 (1.1 %).
- **Chromosome 20 alone is too kind here:** for insertions and deletions of HG007 it says 0.9940, the whole genome 0.9874.
- **`at_dropout` in our quality report shows such a library before any comparison with a truth set.** Look at it for genomes that have none.
- Both are below the first family (HG003 and HG004: 0.9970 and 0.9971 for single bases). Those have a depth of 34 and 38 and reads of 250 bases. Which of the two matters more was not measured.

## 2026-12-26 — `dna` on HG006 failed in the alignment: a node 20 times too slow, then the sorter's limit of 60 seconds

Job 7041775, commit `25e41d2`, 16 cores, failed after 5 h 20 min in the step `align`, with 432 of about 1,070 batches of reads done. Started again on another node as 7044982, where a batch takes 2.3 s; the result follows with HG005 and HG007.

- **The direct cause is the sorter, `mako` of fgumi 0.9.0.** It stopped itself: "pipeline deadlock detected: no progress for 60s with work still in flight". The other programs of the pipe then ended with "Broken pipe", and `align.log` only says "EOF marker is absent", which sounds like a damaged input. The reads are complete, their checksums are right.
- **There was no deadlock. The aligner was too slow to send anything for a minute:** its last batch took 74 s.

| | HG006, failed | HG005 | HG007 |
|---|---|---|---|
| Time for one batch of reads, mean | 42.4 s | 2.6 s | 2.6 s |
| Processor time of the first batch | 765 s | 37 s | 41 s |
| Whole step `align` | stopped after 5 h 19 min | 56 min | 54 min |

- **The node was slow, not the program:** the first batch already needed 20 times the processor time, and both other runs had nodes of the same type, with the same instructions (AVX-512) in use. Why this node is slow is not known.
- `mako` has an option for this, `--deadlock-timeout` (default 10 s; it fails after six times that, and 0 turns it off). Our pipelines do not set it. A larger value would have kept this run alive, though at this speed the alignment alone would have taken about 13 hours, longer than the job's limit of 10.

## 2026-12-26 — weak TF ChIP-seq of ENCODE (R23): the first five experiments, three worth using, one in part, one not

`chromatin` at `d9446d6`, one run for each experiment, 16 cores. ENCODE's complaint is in brackets.

### ENCSR000ANS, CTCF in myotubes (missing control alignments, insufficient read depth)

Job 7043621, 19 min, 26 GB. Two replicates and two controls (ENCSR000ANT), single reads of 36 bases.

| | Replicate 1 | Replicate 2 |
|---|---|---|
| Different fragments | 6.3 M | 13.6 M |
| Aligned | 83.9 % | 88.8 % |
| Duplicates | 38.5 % | 11.5 % |
| Enrichment at gene starts | 4.5 | 3.3 |
| Fragments in peaks | 27.9 % | 19.7 % |
| Peaks | 40,026 | 42,639 |
| ENCODE's peaks of the replicate that we have | 99.5 % (ENCFF270QIR) | 96.2 % (ENCFF211LYY) |

- **The common peaks agree:** of our 35,585, ENCODE has 98.4 % in its default set (ENCFF719TNH, by chance 1.5 %), and we have 82.1 % of its 42,817 (by chance 1.2 %).
- **Our numbers show the weakness:** few fragments in replicate 1, and many copies among its reads (PBC1 0.56).
- **Worth using.** The missing control alignments are a gap in ENCODE's files, not in the reads: both controls are there, with 28.4 and 20.1 M fragments. The depth is low, but CTCF binds so clearly that the peaks are found.

### ENCSR000APM, CTCF in fibroblasts of the skin (missing control alignments, insufficient read depth, severe bottlenecking)

Job 7043622, 17 min, 32 GB. Two replicates, each with its own control (ENCSR000APT), single reads of 36 bases.

| | Replicate 1 | Replicate 2 | Control 1 | Control 2 |
|---|---|---|---|---|
| Different fragments | 6.9 M (ENCODE 7.6 to 8.3 M) | 14.2 M (14.5 to 15.4 M) | **0.1 M** (2.8 to 3.5 M) | 37.5 M (38.6 to 41.3 M) |
| Reads left after trimming | 37 % | | **1 %** | |
| Aligned of these | 73.3 % | 93.6 % | 85.8 % | 94.0 % |
| Mean quality of the bases | 11 | 33 | 2.5 | 33 to 36 |
| Peaks | **0** | 39,664 | | |

- **Replicate 2 is good:** we have 97.0 % of ENCODE's peaks of this replicate (ENCFF006CPM, by chance 1.3 %), and ENCODE has 96.3 % of ours in its default set of both (ENCFF476PYB, by chance 1.5 %).
- **Replicate 1 has no peak, and so there are no common peaks, because its control is almost empty.** That file is from 2008 with very low base qualities, and our filter leaves out 98 % of its 14.1 M reads. ENCODE does not filter by quality and aligns 35 to 38 % of them.
  For replicate 1 itself the filter hardly matters: ENCODE aligns only 36 % of its reads.
- The log of the run warns of both files, but advises to look for a linker, which is not the reason here.

**Again with the good control for both replicates:** job 7044953, 18 min, 33 GB, sheet `samples.ENCSR000APM-control2.tsv`, the same commit. Control 2 is of the same cells and the same laboratory. Only the control of replicate 1 changed.

| | Replicate 1 | Replicate 2 | Both |
|---|---|---|---|
| Peaks | 47,744 (before 0) | 39,664 (the same) | 36,236 (before 0) |
| Fragments in peaks | 38.2 % | 20.2 % | |
| Enrichment at gene starts | 4.9 | 4.4 | |
| ENCODE's peaks that we have, by chance about 1 % | 98.8 % (ENCFF485AHS) | 97.0 % (ENCFF006CPM) | 72.8 % (ENCFF476PYB, default) |
| Our peaks that ENCODE has, by chance 1 to 2 % | 77.3 % | 85.9 % | 99.0 % |

- **Worth using, with the good control for both.** The reads of replicate 1 were never the problem: the empty control alone took away all its peaks. It has only 6.9 M fragments, but the strongest enrichment of the two.
- We have fewer common peaks than ENCODE's default set, 36,236 beside 49,524. We ask for a peak in each replicate alone, and ENCODE chooses by another method (IDR). Whether this explains all of the difference was not measured.

### ENCSR000ARO, EZH2 in fibroblasts of the lung (missing control alignments)

Job 7043623, 14 min, 25 GB. Two replicates and two controls (ENCSR000AMZ), single reads of 36 bases.

| | Replicate 1 | Replicate 2 | Both |
|---|---|---|---|
| Different fragments | 21.1 M (ENCODE 21.4 to 22.7 M) | 25.6 M (26.0 to 27.9 M) | |
| Aligned | 92.9 % | 94.8 % | |
| Enrichment at gene starts | 1.7 | 1.7 | |
| Fragments in peaks | 4.9 % (ENCODE 4.4 %) | 4.6 % (3.3 %) | |
| Peaks | 5,339 | 7,401 | 2,810 |
| ENCODE's peaks that we have, by chance about 1 % | 47.7 % (ENCFF071HYM) | 66.2 % (ENCFF877OES) | 43.7 % (ENCFF078YQZ, default) |
| Our peaks that ENCODE has, by chance 1 to 2 % | 81.1 % | 70.7 % | 93.6 % |

- **Worth using only for its strong peaks, those in both replicates.** The reads and the depth are fine; the enrichment is weak, at ENCODE too.
- The controls are shallow, 7.5 and 3.2 M fragments, less than the samples themselves. That makes weak peaks uncertain.
- EZH2 lies on broad domains, and `fetch` sets `narrow` for every factor, as ENCODE does. A run with `broad` was not tried.

### ENCSR000AUV, CTCF in B cells (missing control alignments)

Job 7043624, 17 min, 27 GB. Two replicates and one control (ENCSR000AUW), single reads of 36 bases.

| | Replicate 1 | Replicate 2 | Both |
|---|---|---|---|
| Different fragments | 19.0 M (ENCODE 19.3 to 20.4 M) | 13.5 M (13.8 to 14.6 M) | |
| Aligned | 94.7 % | 88.1 % | |
| Duplicates | 33.7 % | 26.7 % | |
| Fragments in peaks | 26.9 % | 32.0 % | |
| Peaks | 37,079 | 37,265 | 33,512 |
| ENCODE's peaks that we have, by chance about 2 % | 96.5 % (ENCFF047YPH) | 98.8 % (ENCFF234CIP) | 85.3 % (ENCFF910TER, default) |
| Our peaks that ENCODE has, by chance 2 to 3 % | 88.0 % | 79.2 % | 98.5 % |

- **Worth using, and not weak.** ENCODE's only error is that it has no alignments of the control. The control's reads are there, 32.2 M fragments.

### ENCSR000BGB, FOXP2 in SK-N-MC (control with extremely low depth, extremely low read length)

Job 7043625, 6 min, 19 GB. Two replicates and one control (ENCSR000BOD), single reads of 25 bases.

- **Not worth using with our pipeline: 3 and 46 peaks, none in common**, where ENCODE has 9,497. These are the numbers that the lead found and explained before ([VALIDATION.md](VALIDATION.md#chromatin-results-on-short-reads)), so the result is repeatable.
- The fragments are there, 8.6 and 8.5 M (ENCODE 9.0 and 8.8 M). The control has only 4.5 M and is itself dense at the same places: alone it gives 3,204 peaks, more than either replicate. That is the warning sign in our numbers.

## 2026-12-26 — weak DNase-seq of ENCODE (R23): the first five experiments, three worth using, two only for their strong peaks

`chromatin` at `d9446d6`, the first runs with the way for short reads. These are the first five DNase experiments; the other 40 follow. ENCODE's complaint about each is in brackets.

### ENCSR000EIP, Ishikawa (extremely low SPOT score)

Job 7043616, 42 min, 16 cores, 75 GB. One replicate, two files with single reads of 36 and 50 bases. The linker was cut by `adapter1` in the sheet, which leaves 21 bases of a read.

| | ENCSR000EIP | K562, good library, ENCSR000EOT |
|---|---|---|
| Aligned | 94.9 % | |
| Different fragments | 167.0 M (ENCODE 160.8 M) | 14.4 M |
| Duplicates | 16.0 % | 28.0 % |
| Enrichment at gene starts | 6.6 | 14.7 |
| Fragments in peaks | 15.5 % | 32.5 % |
| Peaks | 173,827 | 76,786 |

| ENCODE's peaks | Ours that ENCODE has (by chance) | ENCODE's that we have (by chance) |
|---|---|---|
| ENCFF227PZR, strict, 122,082 | 56.8 % (3.6 %) | **96.9 %** (5.4 %) |
| ENCFF772TBG, 170,464 | 73.4 % (4.8 %) | **88.1 %** (5.3 %) |
| ENCFF855FJP, the largest, 231,279 | 72.6 % (6.4 %) | 65.3 % (5.6 %) |

- **The way for short reads and linkers works.** The agreement is that of clean reads: for K562 with 36 bases we have 95.0 % and 86.7 % of ENCODE's strict and larger set.
- **Our numbers show the weakness:** the enrichment at gene starts and the fragments in peaks are about half of those of K562.
- **It is worth using.** More than ten times as many fragments make up for the weak enrichment, and the peaks agree. The signal beside the peaks is higher than in a good library, so do not compare heights between the two without a correction.

### ENCSR000EJI, GM18507 (extremely low SPOT score, insufficient read length)

Job 7043618, 9 min, 16 cores, 32 GB. One replicate, three files with reads of 20 bases. The linker was removed before the upload, so the sheet names none, and that is right.

- 33.4 M different fragments, 92.4 % aligned, 12.5 % duplicates, 62,515 peaks with 11.9 % of the fragments; enrichment at gene starts 10.7.
- We have **97.0 % of ENCODE's strict peaks** (ENCFF587IIJ), by chance 2.1 %.
- **Worth using.** The low share of fragments in peaks shows the weakness, the enrichment at gene starts hardly does. Reads of 20 bases are enough for the peaks.

### ENCSR000EJB, GM10248 (extremely low SPOT score)

Job 7043617, 54 min, 16 cores, 93 GB. One replicate, two files with reads of 50 bases, cut to 20 or 21 by `adapter1`.

- 218.7 M different fragments, 95.9 % aligned, 24.2 % duplicates, 176,473 peaks with 12.4 % of the fragments. The enrichment at gene starts is 5.0, the lowest of the first three.
- We have 88.3 % of ENCODE's strict peaks (ENCFF238AOY, by chance 6.2 %) and 77.9 % of its larger set (ENCFF818LFR, by chance 5.9 %). That is less than for the other two (97 % of the strict ones).
- **Worth using only for the strong peaks.** Share of our peaks that ENCODE has in the larger set, by their strength in five equal groups:

| Our peaks | ENCSR000EJB | ENCSR000EIP | By chance |
|---|---|---|---|
| strongest fifth | 100.0 % | 100.0 % | 7 % |
| second | 94.7 % | 99.8 % | 4 to 5 % |
| third | 52.7 % | 93.3 % | 4 to 5 % |
| fourth | 16.2 % | 57.8 % | 4 % |
| weakest fifth | 6.4 % | 16.0 % | 3 % |

  The strongest two fifths of ENCSR000EJB, about 70,600 peaks, have a value of 14.6 or more in column 9 of the narrowPeak file (-log10 q). For ENCSR000EIP the strongest three fifths, about 104,000, have 11.9 or more.
  That ENCODE lacks the others does not prove that they are wrong, but in the weakest fifth the agreement is little better than chance.

### ENCSR000EJX, HPDE6-E6E7 (extremely low SPOT score, footprints missing)

Job 7043620, 21 min, 16 cores, 46 GB. One replicate, the linker cut by `adapter1`, which leaves 20 or 21 bases.

- 88.3 M different fragments, 95.3 % aligned, 9.4 % duplicates, 138,892 peaks with 12.8 % of the fragments; enrichment at gene starts 5.4.
- We have **97.3 % of ENCODE's strict peaks** (ENCFF062RTM, by chance 3.6 %) and 87.7 % of its larger set (ENCFF283RCF, by chance 3.6 %). ENCODE has 77.8 % of ours in the larger set.
- By strength, in five equal groups, ENCODE has 100.0 %, 98.7 %, 91.7 %, 70.4 % and 28.3 % of our peaks (by chance 3 to 5 %). The strongest three fifths have 12.3 or more in column 9.
- **Worth using.** The low enrichment and the low share of fragments in peaks show the weakness, as for ENCSR000EIP.
- **The result is repeatable:** the lead's earlier run of the same reads ([VALIDATION.md](VALIDATION.md#chromatin-results-on-short-reads)) gave the same shares, and the same 138,817 peaks on the chromosomes that are compared.
- One of ENCODE's sets, ENCFF274XBY, has only 88 peaks: ENCODE aligned these reads with their linker in 2017. Do not compare with it.

### ENCSR000EJR, HEK293T (extremely low SPOT score)

Job 7043619, 40 min, 16 cores, 59 GB. One replicate, two files with reads of 36 and 50 bases, cut to 20 or 21 by `adapter1`.

- 155.2 M different fragments, **85.1 % aligned**, 15.7 % duplicates, 177,843 peaks with 13.3 % of the fragments; enrichment at gene starts 6.4.
- We have 93.1 % of ENCODE's strict peaks (ENCFF285OXK, by chance 5.0 %) and 84.3 % of its larger set (ENCFF680DCW, by chance 4.8 %).
- **Worth using only for the strong peaks.** By strength, in five equal groups, ENCODE has 100.0 %, 92.7 %, 45.3 %, 12.8 % and 4.1 % of our peaks in the larger set (by chance 2 to 5 %).
  The strongest two fifths, about 71,000 peaks, have 12.9 or more in column 9.
- **Why fewer reads align: one unreadable base.** Of the file with 36 bases 4.7 % do not align, of the other, ENCFF000SQB, 18.9 %. In seven neighbouring tiles of its flow cell (2202 to 2208 of lane 8) base 8 is `N` in every read that does not align,
  and almost no read of these tiles does align. These are 30.3 M reads, 10 % of the whole sample. Reads of 20 or 21 bases need 19 bases in a row that fit, and an `N` at base 8 leaves at most 13.
  ENCODE's program, bwa `aln`, places 99.9 % of the reads in its unfiltered files, so it does not lose them there.
- The lost reads come from whole tiles, not from certain places of the genome, so they cost depth and should not shift the peaks. That was not tested.

## 2026-12-26 — `dna` on dogs (R11): all five are finished, four are plausible, E419 has too few reads of the dog; no truth set

Commit `25e41d2`, the reference of the dog, 16 cores. Variants are those of chromosome 1 that pass; structural variants are of the whole genome.

| Dog, reads | Job, time, memory | Mean depth | Aligned | Copies of X and Y | Single bases | Insertions and deletions | Transitions per transversion | Two different alleles per two equal ones | Structural variants |
|---|---|---|---|---|---|---|---|---|---|
| COL006_WGS, SRR5190663 | 7041777, 4 h 23 min, 105 GB | 22.3 | 99.8 % | 2.05, 0.01; XX | 185,914 | 65,379 | 2.06 | 0.68 | 38,164 |
| COL008_WGS, SRR5190662 | 7041778, 4 h 45 min, 109 GB | 20.2 | 99.8 % | 1.08, **2.22**; XY | 175,027 | 63,039 | 2.04 | 0.39 | 36,122 |
| COL102_WGS, SRR5190660 | 7041779, 5 h 7 min, 103 GB | 21.3 | 99.7 % | 2.23, 0.02; XX | 171,371 | 61,814 | 2.04 | 0.38 | **42,265** |
| Dalmatian01, SRR7120157 | 7041780, 5 h 53 min, 95 GB | 21.4 | 99.5 % | 2.02, 0.01; XX | 207,194 | 85,352 | 2.02 | 1.14 | 41,478 |
| E419, SRR34539791 | 7041781, 6 h 33 min, 55 GB | **7.9** | **77.4 %** | 2.00, 0.12; XX | 197,915 | 76,229 | 2.04 | 1.16 | 26,711 |

- Of the time, the alignment took 24 to 29 min and the small variants 3 h 33 min to 3 h 49 min.
- **There are more than twice as many structural variants as in a human genome, and most of the surplus has a known size.** 13,302 of the 27,008 deletions have 150 to 249 bases; uk1097F9 has 402 of that size among 8,857.
  COL008_WGS has 12,863 among 25,756. That is the length of SINEC, a short mobile element of the dog that is known to be present in some dogs and missing in others.
  The lead checked the sequence for the first dog: 94 % of these deletions share the same short sequence, 7 % at places moved by 20,000 bases ([VALIDATION.md](VALIDATION.md)).
- 69 % of the structural variants are on both copies in the first two dogs, in uk1097F9 39 %. That goes with the low 0.68 and 0.39 of the small variants: these dogs have fewer places with two different alleles than a person, as expected for a breed.
- **2.22 copies of Y in COL008_WGS come from the reference, not from an extra Y.** The depth on Y is even, 24 to 28 from 1.0 to 1.7 and from 2.5 to 3.5 million bases, also for reads with a mapping quality of 20 or more, where one copy would give 10.
  In 1.6 million bases of Y, 5,992 places have two alleles with about half of the reads each; a million bases of X have 5. Two equal Y chromosomes would show almost none. So the reads of two copies that differ in about 0.4 % of their bases lie on one place of the reference.
  X has 1.08 copies, and the female dogs have 0.01 to 0.12 of Y, so these reads are not from X. **Do not use variants on Y of a male dog with this reference, and expect about 2 for its `y_copies`.** The sex is found correctly. No second male dog is here to confirm it.
- **COL102_WGS has thousands of false structural variants, made by its library.** 3.5 and 3.9 % of its reads 1 and 2 are chimeric, joined from two places; in the other two dogs it is 0.5 to 0.8 %.
  It has 2,654 inversions under 250 bases (the others 114 and 63) and 3,821 translocations (69 and 45), and nearly all of them are on one copy only. Our filter lets them pass. Leave out these two kinds for this dog.
  Its deletions are like those of the others: 24,564, of which 12,102 have 150 to 249 bases. A high share of chimeric reads in `alignment-metrics.txt` is the sign to look for.
- **Dalmatian01 has the most variants, and nothing in its numbers points to the library.** Its reads are rarely chimeric (1.0 %), with 67 inversions under 250 bases and 82 translocations, as in the first two dogs. 12,772 of its 27,917 deletions have 150 to 249 bases.
  It has more places with two different alleles than the others, 1.14 per two equal ones, so it is less inbred or further from the dog of the reference; which one was not looked into. 28.7 % of its reads are copies.
- **COL008_WGS and COL102_WGS have few reads where A and T are frequent:** `at_dropout` is 5.9 and 5.2 %, in COL006_WGS 0.6 and in Dalmatian01 1.3. In the human HG007 a value of 8.6 went with three times as many missed insertions and deletions. So these two probably miss more than the others; without a truth set this cannot be measured.
- **E419 is too shallow to compare with the others: a depth of 7.9, and 23 % of its reads are not from the dog.** At this depth many places with two different alleles look as if they had one, so its count of variants is not reliable. It has a third fewer structural variants than Dalmatian01.
  - The reads that do not align are probably mostly from bacteria, as in a sample of saliva. 87 % of them have a reading frame without a stop, as genes of bacteria do; with their bases shuffled 38 %, and reads of the dog itself 56 %. The public record does not say what was sampled, and the species were not looked up.
  - The run was not faster for it: the small variants took 5 h 58 min, longer than in any other dog. Why was not looked into.
- DeepVariant and the filter for structural variants were made for human genomes. Nothing here tells how many calls are wrong.

## 2026-12-26 — the other 58 CAGE experiments (R24): all finished, no linker is left, two are not worth using

`ends` at `33da3a7`, linkers by `fetch`, 16 cores for each batch.

| Batch | Job | Experiments | Libraries | Time | Memory |
|---|---|---|---|---|---|
| 1 | 7043308 | 12 | 21 | 1 h 47 min | 20 GB |
| 2 | 7043310 | 12 | 21 | 1 h 51 min | 19 GB |
| 3 | 7043312 | 12 | 20 | 1 h 31 min | 19 GB |
| 4 | 7043314 | 11 | 20 | 1 h 51 min | 20 GB |
| 5 | 7043316 | 11 | 21 | 1 h 53 min | 19 GB |

- **`linker_left` is 0 in all 103 libraries, and in each of them more reads have one place than at ENCODE.** Our shares here are of the trimmed reads, ENCODE's of the raw ones; per raw read ours are lower, but still above ENCODE's, see [VALIDATION.md](VALIDATION.md). The gain is largest where ENCODE has 11 to 32 %: ours are 66 to 86 % there, without the weak ENCSR000CIZ.
- The replicates agree at 0.72 to 0.95. The correlation is for windows of 100 bases on chromosome 1, counted over all libraries of the batch.
  The lowest is the melanocytes, ENCSR000CKY: 98 % of the reads of replicate 2 begin where another read begins, more than in any other library.
- **Seven libraries are weak, all of them the only library of their experiment.** The seventh, ENCSR000CIY, is described below. For each of the other six there is a better experiment on the same cells and the same fraction, except for the nucleolus:

| Weak experiment | Cells and fraction | Reads that begin with the G of the cap | In one place: ours | Rank correlation with the better experiment | Replicates of the better one | Better experiment |
|---|---|---|---|---|---|---|
| ENCSR000CIR | GM12878, cytosol | 0.2 % | 45.0 % | 0.20 and 0.19 | 0.83 | ENCSR000CJZ |
| ENCSR000CIZ | keratinocyte, cytosol | 9.3 % | 34.8 % | 0.54 and 0.52 | 0.81 | ENCSR000CJQ |
| ENCSR000CJA | keratinocyte, nuclei | 11.2 % | 53.2 % | 0.61 and 0.58 | 0.87 | ENCSR000CJR |
| ENCSR000CIW | HepG2, cytosol | 18.0 % | 69.7 % | 0.46 and 0.47 | 0.83 | ENCSR000CJK |
| ENCSR000CIT | GM12878, nucleolus | 18.4 % | 54.9 % | 0.46 and 0.45 | 0.83 | none; compared with the cytosol, ENCSR000CJZ |
| ENCSR000CIV | umbilical vein, cytosol | 25.4 % | 54.9 % | 0.57 and 0.59 | 0.90 | ENCSR000CJF |

  These correlations are counted over 23 libraries together, so they differ a little from those in the long table.
  Each fits its own kind of cells best or nearly so, which speaks against exchanged samples. Most other libraries have 40 to 71 % with the G of the cap. The length of the reads is not the reason: most good libraries have 36 bases too.
- **ENCSR000CIR is not worth using.** `fetch` found no linker, and that is right: the uploaded reads have 26 bases, though ENCODE's record says 36, so the linker was cut before the upload, and probably the G of the cap with it.
  The starts are not shifted by this: compared with ENCSR000CJZ they fit best without a shift. 44 % of its aligned reads are left out for an unclear start; why was not looked at.
- **ENCSR000CIY, nuclei of HepG2, is not worth using: it does not show where RNA starts.** Only 3.1 % of its ends lie near known starts and 3.2 % of its reads begin with the G of the cap. In ENCSR000CJL, the better experiment on the same nuclei, it is 62 and 69 %, and 49 and 55 %.
  The rank correlation with that experiment is -0.35 and -0.34, while its own replicates agree at 0.87. With the strands exchanged it does not fit either (-0.80, counted over other windows), so this is not the fault for which `fetch` leaves out four experiments.
  90 % of its ends do lie on the strand of the gene, and 13 % of the first million reads have ten T in a row (ENCSR000CJL: under 1 %). So it looks like pieces from anywhere in the RNA; the cause in the laboratory is not known.
  None of the numbers in the long table but `Near known starts` shows it. ENCODE names no error for depth or signal.
- ENCSR000CKO, nuclei of umbilical vein, fits only the other experiment on such nuclei, ENCSR000CJG (0.54 and 0.57). Its share of the cap's G is normal, 44 %.

| Experiment, cells, replicate | Reads | `linker_left` | In one place: ENCODE | In one place: ours | Starts counted | Near known starts | Rank correlation with the other replicate |
|---|---|---|---|---|---|---|---|
| ENCSR000CIL, K562, 1 | 24.5 M | 0 | 66.2 % | 74.0 % | 21.3 M | 80.8 % | 0.88 |
| ENCSR000CIL, K562, 2 | 19.3 M | 0 | 63.3 % | 73.4 % | 16.2 M | 82.0 % |  |
| ENCSR000CIM, K562, 1 | 22.5 M | 0 | 62.1 % | 73.7 % | 19.5 M | 66.1 % | 0.88 |
| ENCSR000CIM, K562, 2 | 20.3 M | 0 | 66.4 % | 77.1 % | 17.3 M | 66.2 % |  |
| ENCSR000CIR, GM12878, 1 | 22.2 M | 0 | 36.7 % | 45.0 % | 7.6 M | 68.8 % | one library |
| ENCSR000CIT, GM12878, 1 | 31.9 M | 0 | 42.0 % | 54.9 % | 25.6 M | 39.3 % | one library |
| ENCSR000CIV, endothelial cell of umbilical vein, 1 | 13.2 M | 0 | 42.9 % | 54.9 % | 10.9 M | 59.1 % | one library |
| ENCSR000CIW, HepG2, 1 | 18.7 M | 0 | 52.5 % | 69.7 % | 14.7 M | 59.8 % | one library |
| ENCSR000CIY, HepG2, 1 | 21.2 M | 0 | 46.9 % | 61.5 % | 14.9 M | 3.1 % | one library |
| ENCSR000CIZ, keratinocyte, 1 | 21.7 M | 0 | 21.8 % | 34.8 % | 16.8 M | 46.3 % | one library |
| ENCSR000CJA, keratinocyte, 1 | 28.3 M | 0 | 41.2 % | 53.2 % | 23.6 M | 29.1 % | one library |
| ENCSR000CJB, H1, 1 | 24.5 M | 0 | 67.0 % | 75.0 % | 21.0 M | 76.0 % | 0.89 |
| ENCSR000CJB, H1, 2 | 22.8 M | 0 | 67.0 % | 75.2 % | 19.7 M | 72.5 % |  |
| ENCSR000CJC, H1, 2 | 24.2 M | 0 | 67.3 % | 75.8 % | 20.8 M | 79.5 % | one library |
| ENCSR000CJD, H1, 2 | 23.9 M | 0 | 64.5 % | 74.3 % | 20.1 M | 64.5 % | one library |
| ENCSR000CJE, endothelial cell of umbilical vein, 1 | 25.7 M | 0 | 70.0 % | 77.8 % | 22.3 M | 79.1 % | 0.88 |
| ENCSR000CJE, endothelial cell of umbilical vein, 2 | 27.0 M | 0 | 64.3 % | 76.7 % | 22.6 M | 76.0 % |  |
| ENCSR000CJF, endothelial cell of umbilical vein, 3 | 25.4 M | 0 | 64.6 % | 73.4 % | 22.5 M | 63.8 % | 0.93 |
| ENCSR000CJF, endothelial cell of umbilical vein, 4 | 26.5 M | 0 | 64.4 % | 73.6 % | 23.6 M | 58.0 % |  |
| ENCSR000CJG, endothelial cell of umbilical vein, 3 | 26.6 M | 0 | 65.4 % | 75.4 % | 22.8 M | 35.5 % | 0.91 |
| ENCSR000CJG, endothelial cell of umbilical vein, 4 | 25.3 M | 0 | 68.2 % | 77.2 % | 22.2 M | 41.4 % |  |
| ENCSR000CJH, HeLa-S3, 1 | 19.8 M | 0 | 68.6 % | 77.1 % | 17.1 M | 80.6 % | 0.87 |
| ENCSR000CJH, HeLa-S3, 2 | 22.7 M | 0 | 68.6 % | 78.1 % | 19.5 M | 83.2 % |  |
| ENCSR000CJI, HeLa-S3, 1 | 15.8 M | 0 | 68.4 % | 78.0 % | 13.4 M | 66.0 % | 0.88 |
| ENCSR000CJI, HeLa-S3, 2 | 27.7 M | 0 | 67.4 % | 79.4 % | 23.3 M | 69.8 % |  |
| ENCSR000CJJ, HeLa-S3, 1 | 25.8 M | 0 | 65.5 % | 76.3 % | 21.9 M | 78.4 % | 0.88 |
| ENCSR000CJJ, HeLa-S3, 2 | 22.4 M | 0 | 60.5 % | 75.3 % | 18.2 M | 76.6 % |  |
| ENCSR000CJK, HepG2, 1 | 19.8 M | 0 | 70.8 % | 80.3 % | 17.3 M | 79.2 % | 0.87 |
| ENCSR000CJK, HepG2, 2 | 22.8 M | 0 | 66.9 % | 77.2 % | 19.8 M | 74.4 % |  |
| ENCSR000CJL, HepG2, 1 | 21.2 M | 0 | 71.5 % | 80.6 % | 18.6 M | 61.9 % | 0.89 |
| ENCSR000CJL, HepG2, 2 | 23.2 M | 0 | 72.4 % | 80.8 % | 20.5 M | 68.5 % |  |
| ENCSR000CJM, HepG2, 1 | 26.2 M | 0 | 63.7 % | 74.4 % | 22.9 M | 60.8 % | 0.93 |
| ENCSR000CJM, HepG2, 2 | 26.8 M | 0 | 68.2 % | 77.0 % | 23.9 M | 62.1 % |  |
| ENCSR000CJN, K562, 1 | 20.5 M | 0 | 64.4 % | 73.2 % | 17.6 M | 74.2 % | 0.87 |
| ENCSR000CJN, K562, 2 | 24.3 M | 0 | 64.7 % | 73.7 % | 20.6 M | 77.2 % |  |
| ENCSR000CJO, MCF-7, 1 | 27.7 M | 0 | 62.9 % | 71.5 % | 24.0 M | 62.5 % | 0.76 |
| ENCSR000CJO, MCF-7, 2 | 9.9 M | 0 | 69.0 % | 76.4 % | 8.7 M | 75.6 % |  |
| ENCSR000CJP, keratinocyte, 1 | 24.4 M | 0 | 67.7 % | 77.1 % | 21.1 M | 81.7 % | 0.86 |
| ENCSR000CJP, keratinocyte, 2 | 23.9 M | 0 | 69.3 % | 77.6 % | 21.0 M | 79.8 % |  |
| ENCSR000CJQ, keratinocyte, 3 | 26.4 M | 0 | 64.3 % | 73.5 % | 23.4 M | 63.6 % | 0.85 |
| ENCSR000CJQ, keratinocyte, 4 | 15.2 M | 0 | 37.4 % | 61.5 % | 10.4 M | 70.8 % |  |
| ENCSR000CJR, keratinocyte, 3 | 26.4 M | 0 | 68.3 % | 78.0 % | 23.3 M | 48.1 % | 0.90 |
| ENCSR000CJR, keratinocyte, 4 | 26.0 M | 0 | 68.0 % | 77.7 % | 22.6 M | 58.3 % |  |
| ENCSR000CJS, HeLa-S3, 1 | 24.2 M | 0 | 46.8 % | 60.3 % | 16.3 M | 79.8 % | one library |
| ENCSR000CJU, SK-N-SH, 1 | 15.1 M | 0 | 71.9 % | 79.3 % | 13.4 M | 71.3 % | 0.84 |
| ENCSR000CJU, SK-N-SH, 2 | 13.3 M | 0 | 74.2 % | 80.4 % | 12.0 M | 73.9 % |  |
| ENCSR000CJV, A549, 1 | 15.9 M | 0 | 72.5 % | 78.6 % | 14.4 M | 73.1 % | 0.82 |
| ENCSR000CJV, A549, 2 | 10.5 M | 0 | 69.5 % | 77.0 % | 9.2 M | 72.7 % |  |
| ENCSR000CJW, AG04450, 1 | 20.6 M | 0 | 73.3 % | 81.4 % | 18.3 M | 75.9 % | 0.87 |
| ENCSR000CJW, AG04450, 2 | 16.9 M | 0 | 73.3 % | 81.0 % | 15.2 M | 75.8 % |  |
| ENCSR000CJX, BJ, 1 | 15.6 M | 0 | 73.4 % | 81.2 % | 13.8 M | 76.7 % | 0.84 |
| ENCSR000CJX, BJ, 2 | 14.1 M | 0 | 59.9 % | 74.2 % | 11.5 M | 74.8 % |  |
| ENCSR000CJY, GM12878, 1 | 21.2 M | 0 | 62.4 % | 76.6 % | 17.5 M | 63.7 % | 0.89 |
| ENCSR000CJY, GM12878, 2 | 22.6 M | 0 | 64.4 % | 76.4 % | 19.0 M | 65.5 % |  |
| ENCSR000CJZ, GM12878, 1 | 23.1 M | 0 | 67.1 % | 76.8 % | 19.6 M | 79.9 % | 0.86 |
| ENCSR000CJZ, GM12878, 2 | 22.9 M | 0 | 69.3 % | 78.0 % | 20.1 M | 79.3 % |  |
| ENCSR000CKA, GM12878, 1 | 21.4 M | 0 | 65.0 % | 75.4 % | 18.0 M | 71.6 % | 0.89 |
| ENCSR000CKA, GM12878, 2 | 23.8 M | 0 | 66.7 % | 76.1 % | 20.3 M | 73.1 % |  |
| ENCSR000CKB, A549, 3 | 55.6 M | 0 | 23.7 % | 80.5 % | 52.0 M | 79.4 % | 0.91 |
| ENCSR000CKB, A549, 4 | 75.9 M | 0 | 24.9 % | 82.1 % | 71.1 M | 85.3 % |  |
| ENCSR000CKC, A549, 3 | 70.7 M | 0 | 17.1 % | 81.6 % | 65.8 M | 69.0 % | 0.88 |
| ENCSR000CKC, A549, 4 | 71.9 M | 0 | 28.7 % | 82.7 % | 66.2 M | 61.7 % |  |
| ENCSR000CKD, B cell, 1 | 45.9 M | 0 | 24.7 % | 71.0 % | 40.4 M | 75.4 % | 0.87 |
| ENCSR000CKD, B cell, 2 | 47.1 M | 0 | 28.3 % | 73.7 % | 42.2 M | 75.2 % |  |
| ENCSR000CKE, hematopoietic multipotent progenitor cell, 1 | 69.4 M | 0 | 24.3 % | 77.5 % | 64.2 M | 78.6 % | one library |
| ENCSR000CKK, osteoblast, 1 | 57.9 M | 0 | 22.5 % | 75.9 % | 49.1 M | 87.5 % | 0.85 |
| ENCSR000CKK, osteoblast, 2 | 54.8 M | 0 | 21.9 % | 75.0 % | 46.5 M | 88.7 % |  |
| ENCSR000CKN, vein endothelial cell, 1 | 31.1 M | 0 | 19.9 % | 82.7 % | 29.2 M | 86.6 % | 0.85 |
| ENCSR000CKN, vein endothelial cell, 2 | 20.4 M | 0 | 21.2 % | 83.0 % | 19.2 M | 89.6 % |  |
| ENCSR000CKO, endothelial cell of umbilical vein, 1 | 28.7 M | 0 | 60.3 % | 77.5 % | 22.6 M | 62.0 % | one library |
| ENCSR000CKP, fibroblast of villous mesenchyme, 1 | 47.2 M | 0 | 26.1 % | 78.1 % | 40.7 M | 89.1 % | 0.88 |
| ENCSR000CKP, fibroblast of villous mesenchyme, 2 | 50.6 M | 0 | 25.4 % | 77.2 % | 43.1 M | 87.5 % |  |
| ENCSR000CKQ, subcutaneous preadipocyte, 1 | 52.6 M | 0 | 17.3 % | 83.2 % | 49.9 M | 86.1 % | 0.81 |
| ENCSR000CKQ, subcutaneous preadipocyte, 2 | 13.8 M | 0 | 17.7 % | 81.5 % | 13.1 M | 86.6 % |  |
| ENCSR000CKR, IMR-90, 1 | 44.1 M | 0 | 27.9 % | 78.6 % | 39.0 M | 74.0 % | 0.94 |
| ENCSR000CKR, IMR-90, 2 | 45.2 M | 0 | 37.5 % | 73.0 % | 37.2 M | 73.5 % |  |
| ENCSR000CKS, IMR-90, 1 | 44.2 M | 0 | 26.5 % | 83.7 % | 39.7 M | 60.6 % | 0.93 |
| ENCSR000CKS, IMR-90, 2 | 53.7 M | 0 | 22.6 % | 83.6 % | 48.0 M | 66.5 % |  |
| ENCSR000CKT, IMR-90, 1 | 45.1 M | 0 | 26.9 % | 78.8 % | 39.7 M | 74.1 % | 0.91 |
| ENCSR000CKT, IMR-90, 2 | 45.1 M | 0 | 32.5 % | 66.2 % | 33.1 M | 69.8 % |  |
| ENCSR000CKU, MCF-7, 3 | 34.5 M | 0 | 24.6 % | 77.3 % | 31.9 M | 78.4 % | 0.93 |
| ENCSR000CKU, MCF-7, 4 | 51.7 M | 0 | 21.7 % | 77.3 % | 47.7 M | 81.2 % |  |
| ENCSR000CKV, MCF-7, 3 | 43.0 M | 0 | 23.3 % | 82.1 % | 39.1 M | 53.8 % | 0.90 |
| ENCSR000CKV, MCF-7, 4 | 21.5 M | 0 | 28.6 % | 78.1 % | 18.5 M | 53.5 % |  |
| ENCSR000CKW, CD14-positive monocyte, 1 | 46.6 M | 0 | 21.4 % | 77.9 % | 41.0 M | 76.4 % | 0.91 |
| ENCSR000CKW, CD14-positive monocyte, 2 | 46.4 M | 0 | 26.4 % | 77.5 % | 40.8 M | 76.6 % |  |
| ENCSR000CKX, fibroblast of dermis, 1 | 68.8 M | 0 | 18.4 % | 80.8 % | 62.5 M | 87.8 % | 0.83 |
| ENCSR000CKX, fibroblast of dermis, 2 | 48.7 M | 0 | 26.0 % | 75.7 % | 41.4 M | 89.2 % |  |
| ENCSR000CKY, melanocyte of skin, 1 | 20.7 M | 0 | 21.2 % | 85.5 % | 19.5 M | 86.0 % | 0.72 |
| ENCSR000CKY, melanocyte of skin, 2 | 73.2 M | 0 | 13.5 % | 79.0 % | 64.7 M | 78.6 % |  |
| ENCSR000CKZ, melanocyte of skin, 1 | 73.1 M | 0 | 10.7 % | 80.2 % | 66.3 M | 72.5 % | 0.76 |
| ENCSR000CKZ, melanocyte of skin, 2 | 35.0 M | 0 | 23.6 % | 84.2 % | 32.4 M | 84.7 % |  |
| ENCSR000CLA, SK-N-SH, 3 | 48.4 M | 0 | 20.5 % | 79.2 % | 44.7 M | 78.6 % | 0.94 |
| ENCSR000CLA, SK-N-SH, 4 | 61.4 M | 0 | 23.1 % | 79.8 % | 57.5 M | 78.6 % |  |
| ENCSR000CLB, SK-N-SH, 3 | 74.6 M | 0 | 12.1 % | 85.7 % | 69.6 M | 65.4 % | 0.94 |
| ENCSR000CLB, SK-N-SH, 4 | 62.3 M | 0 | 23.7 % | 85.1 % | 58.0 M | 61.4 % |  |
| ENCSR000CLC, SK-N-SH, 3 | 74.3 M | 0 | 16.5 % | 80.1 % | 70.2 M | 74.7 % | 0.95 |
| ENCSR000CLC, SK-N-SH, 4 | 62.2 M | 0 | 21.2 % | 80.0 % | 58.5 M | 75.4 % |  |
| ENCSR000CLD, skeletal muscle satellite cell, 1 | 59.3 M | 0 | 20.9 % | 81.6 % | 55.2 M | 88.4 % | 0.89 |
| ENCSR000CLD, skeletal muscle satellite cell, 2 | 65.5 M | 0 | 19.7 % | 79.5 % | 60.0 M | 88.6 % |  |
| ENCSR000CLG, mesenchymal stem cell of Wharton's jelly, 1 | 45.1 M | 0 | 16.8 % | 85.3 % | 42.6 M | 88.1 % | 0.87 |
| ENCSR000CLG, mesenchymal stem cell of Wharton's jelly, 2 | 62.8 M | 0 | 11.7 % | 83.5 % | 59.0 M | 88.9 % |  |
| ENCSR000CLH, HeLa-S3, 1 | 28.0 M | 0 | 53.1 % | 73.1 % | 19.5 M | 70.2 % | one library |

## 2026-12-26 — CAGE by `fetch` alone (R24): the first three experiments, no linker is left

`ends` at `33da3a7`, which fills in the linkers by itself. Job 7043205, 14 min, 9 GB. These are the last three of the eight CAGE experiments that ENCODE marks as weak.

| Experiment, replicate | Reads | `linker_left` | In one place: ENCODE | In one place: ours | Starts counted | Near known starts | Rank correlation with the other replicate |
|---|---|---|---|---|---|---|---|
| ENCSR000CKM, epithelium of the placenta, 1 | 11.8 M | 0 | 0.4 % | 78.0 % | 10.7 M | 83.6 % | 0.39 |
| the same, 2 | 2.1 M | 0 | 15.6 % | 65.5 % | 1.6 M | 84.0 % | |
| ENCSR000CLE, stem cell of fat, 1 | 13.4 M | 0 | 0.4 % | 77.4 % | 12.1 M | 79.9 % | 0.75 |
| the same, 2 | 22.5 M | 0 | 0.3 % | 73.7 % | 19.5 M | 83.6 % | |
| ENCSR000CLF, stem cell of the bone marrow, 1 | 14.2 M | 0 | 0.5 % | 78.7 % | 13.0 M | 87.7 % | 0.59 |
| the same, 2 | 7.7 M | 0 | 10.2 % | 76.0 % | 6.8 M | 89.1 % | |

- **The new step works:** the sheet of `fetch` has the same linkers that were put in by hand for the first five, and `linker_left` is 0 everywhere. ENCODE's tracks of these libraries are nearly empty.
- **The two replicates of ENCSR000CKM do not agree well, and the depth is not the reason.** The correlation is for windows of 100 bases on chromosome 1. Counted for this pair alone it is 0.28. When replicate 1 is thinned to the size of replicate 2, it still agrees with the rest of itself at 0.70.
  So the two libraries differ, by the donor, the cells or the quality; which of them is right cannot be said from here. Use replicate 2 with care.
- ENCSR000CLF has a milder form of this: 0.50 for the pair alone, 0.86 by the depth. For ENCSR000CLE it is 0.60 and 0.89. No barcode marks the copies, so what the depth allows is rather lower than these numbers.

## 2026-12-26 — `ends` on SRSF1 again (R22): the short fragments are back, 98 % of ENCODE's places

ENCSR321PWZ, single reads, at `9990624`, job 7042003, 44 min, 26 GB. The step found the barcode `GATATCGA` by itself and cut the second adapter; the sheet names no adapter. Each replicate has its own input now, ENCSR961NOR replicate 1 and 2.
Compared on chromosome 1 with ENCODE's alignments, job 7042285:

| Replicate, strand | ENCODE's places that we have: first run | Longer adapter in the sheet | Now | Places with the same count, now | Correlation of the counts, now |
|---|---|---|---|---|---|
| 1, plus | 90.2 % | 93.2 % | 97.8 % | 92.0 % | 0.86 |
| 1, minus | 90.4 % | 93.3 % | 97.9 % | 92.1 % | 0.77 |
| 2, plus | 91.7 % | 94.5 % | 97.9 % | 92.6 % | 0.81 |
| 2, minus | 91.8 % | 94.6 % | 97.8 % | 92.9 % | 0.60 |

- We count 18.5 and 15.4 million crosslinks, before 17.0 and 14.5 million. That puts SRSF1 level with the other eCLIP experiments, which have 96 to 98 % of ENCODE's places.
- The places agree to the base: moved by one base, the correlation falls to 0.37 or less.
- Why the counts of replicate 2, minus strand, correlate with only 0.60 was not looked at. For U2AF1 such a low value came from small RNA genes. No motif was counted.

## 2026-12-26 — weak experiments of ENCODE (R23), as they finish: do our quality numbers show the weakness?

At `9990624`, 16 cores for each run. The experiments are the first five of each kind in KronGenome's list of those that ENCODE itself marks as weak.

### Histone ChIP-seq: one experiment, H3K36me3 in testis, ENCSR561MYM

Six others of this kind are closed. Job 7042010, 25 min, 35 GB. One replicate with single reads of 76 bases, control ENCSR215WNN.

| | H3K36me3 | Control |
|---|---|---|
| Fragments kept | 93.6 M | 57.4 M |
| Duplicates | 7.3 % | 6.7 % |
| Enrichment at gene starts | 1.02 | 1.12 |
| RSC | 0.75 | 0.79 |
| Broad peaks | 0 | |
| Fragments of chromosome 1 in bodies of protein-coding genes | 55.7 % | 52.4 % |
| The same intervals moved by 5 million bases | 50.3 % | 50.0 % |

- **The library is weak, also with the right length of the fragments.** This run took 66 bases, a false peak near the length of the reads. The lead called the peaks again with 200 bases (job 7043069): still none. The estimate is mended since `96c3f68`, and NSC is no longer in the table.
- Our numbers show a weakness, no peak at all. ENCODE's numbers are weak too: ENCODE's own default file has 828 peaks with 0.04 % of its reads in them, and its NSC is 1.004.
- **ENCODE's complaint does not name the real problem.** It says that the control is missing and the depth is low. The depth is fine here: we use all six files of reads, more than twice the fragments of ENCODE's newest alignment (41.0 M), and still find no peak. So the antibody most likely enriched very little.
- A trace of the mark is there. This mark lies in the bodies of active genes, and the odds of a fragment to lie in a gene are 1.14 times those of the control. That is too little to use the track as a signal for single genes.
- **NSC is missing just where it would warn.** `signal_quality.py` leaves it empty when the lowest correlation of the two strands is zero or less. That is so for both libraries here.
  It also estimates the length of the fragments as 66 bases, less than a read; ENCODE estimates 200. That estimate was not looked at further.
- Our peaks were not compared with ENCODE's one by one, since we have none.

### CAGE: five experiments, and four of them are not weak at all

Job 7042032, 41 min, 19 GB. Nine libraries of 2012 with single reads of 51 bases. The first nine bases of a read and the adapter at its end are linkers, cut by `trim1` and `adapter1` in the sheet.

| Experiment, replicate | Reads | In one place: ENCODE | In one place: ours | Starts counted | Near known starts | Ribosomal |
|---|---|---|---|---|---|---|
| ENCSR000CKF, fibroblast of the aorta, 1 | 29.2 M | 10.6 % | 80.9 % | 27.1 M | 87.5 % | 0.02 % |
| the same, 2 | 20.5 M | 0.4 % | 77.6 % | 18.5 M | 88.0 % | 0.01 % |
| ENCSR000CKG, endothelium of the aorta, 1 | 29.4 M | 0.4 % | 76.5 % | 26.5 M | 85.9 % | 0.02 % |
| the same, 2 | 12.8 M | 0.3 % | 71.0 % | 11.2 M | 74.7 % | 0.04 % |
| ENCSR000CKI, hair follicle, 1 | 10.2 M | 0.4 % | 77.6 % | 9.0 M | 86.3 % | 0.01 % |
| the same, 2 | 2.0 M | 3.5 % | 34.4 % | 0.8 M | 62.5 % | 0.01 % |
| ENCSR000CKJ, mammary epithelium, 1 | 21.2 M | 0.4 % | 74.1 % | 18.7 M | 77.6 % | 0.04 % |
| ENCSR000CKL, pericyte of the placenta, 1 | 76.9 M | 15.0 % | 72.4 % | 62.8 M | 88.6 % | 0.04 % |
| the same, 2 | 44.5 M | 0.5 % | 82.0 % | 41.5 M | 87.2 % | 0.01 % |

- **ENCODE's complaint "extremely low read depth" comes from its processing, not from the libraries.** It aligned less than 1 % of the reads of six of the nine. The likely reason is that the linkers were not cut: our runs differ in that, and the reads align.
- **The starts are real.** On chromosome 1, in windows of 100 bases, each replicate agrees best with the other one of its own cell type: rank correlation 0.77 (CKF), 0.79 (CKG) and 0.77 (CKL), with other cell types 0.44 to 0.75. CKJ has one replicate, so it lacks this check.
- **One library is really poor, ENCSR000CKI replicate 2**, and our numbers show it: 2 million reads, a third of them in one place, and a rank correlation of 0.20 with its own replicate. Do not use it.
- 87 to 96 % of the reads are copies by position. Without a barcode nobody can tell copies from many molecules of one start, so none is removed.
- In replicate 1 of CKL, 12 % of the reads have no linker at the start and lose nine real bases, so their starts are nine bases off.
- Our starts were not compared with ENCODE's tracks, which rest on too few reads.

### ATAC-seq: three experiments, weak in depth but not in signal

Job 7042033, 36 min, 41 GB. Pairs of 100 bases.

| Experiment, replicate | Fragments kept | Distinct fragments of all (NRF) | Mitochondrial | Enrichment at gene starts | Fragments in peaks | Peaks | ENCODE's strict peaks that we have | Our peaks in ENCODE's default kind |
|---|---|---|---|---|---|---|---|---|
| ENCSR019XCN, CD8 T cell, effector memory, 1 | 13.2 M | 0.54 | 4 % | 15.5 | 17.1 % | 36,643 | 97.7 % | 94.4 % |
| the same, 2 | 31.4 M | 0.83 | 3 % | 12.9 | 13.8 % | 46,235 | 98.0 % | 91.3 % |
| ENCSR165FYY, CD8 T cell, central memory, 1 | 4.9 M | 0.13 | 11 % | 24.4 | 45.8 % | 43,832 | 97.7 % | 93.5 % |
| the same, 2 | 10.8 M | 0.26 | 12 % | 24.5 | 50.3 % | 56,477 | 98.4 % | 93.5 % |
| ENCSR946MAI, left ventricle, 1 | 8.0 M | 0.94 | 43 % | 15.3 | 29.0 % | 73,578 | 98.7 % | 87.5 % |

- **Our numbers show ENCODE's complaints.** Fragments kept and NRF agree with ENCODE's own within 6 % and 0.04. ENCSR165FYY is almost used up: more sequencing would give mostly copies. ENCSR946MAI lost 43 % to mitochondria.
- **All three are worth using for the places of open chromatin.** We find 98 to 99 % of the strict peaks of ENCODE. The counts within a peak are noisy where few fragments are left, above all in ENCSR165FYY replicate 1.
- ENCSR019XCN is the weakest in signal, with 14 to 17 % of its fragments in peaks; ENCODE says so too.
- The three ran in one sheet, so the set of common peaks (92,362) mixes T cells with heart. It is not the set of any one experiment: use the peaks of each replicate.

## 2026-12-26 — `ends` on RBFOX2 again (R22): comparing copies by both ends changes almost nothing

ENCSR987FTF, replicate 1, with its input ENCSR799EKA, at `9990624`, job 7042004, 16 min, 20 GB. The first run was at `b91d488`, its numbers are in [VALIDATION.md](VALIDATION.md).

| Library | Crosslinks counted, first run | Now | Change |
|---|---|---|---|
| RBFOX2 | 6,082,092 | 6,082,123 | 31 more |
| Input | 10,732,082 | 10,732,969 | 887 more, 0.008 % |

On chromosome 1 the tracks of reads with one place are the same on every base in both runs, both strands, RBFOX2 and input. So the agreement with ENCODE is the same too: we have 96.4 % of its places for RBFOX2 on both strands and 98.8 % for the input.
The motif was not counted again, since these tracks did not change. The tracks of the other chromosomes and those with several places were not compared.

## 2026-12-26 — ENCODE experiments for KronGenome (R20): ChIP-seq of histone marks, as they finish

`chromatin` at `bffb1ba`, 16 cores for each experiment, two replicates each. The first three are motor neurons with one control, ENCSR863PSM is the cell line BLaER1 with single reads and a control for each replicate. H3K4me1 is called as broad peaks.

| Experiment | Job, time, memory | Sample | Fragments kept | Duplicates | Enrichment at gene starts | NSC, RSC | Peaks | Fragments in peaks |
|---|---|---|---|---|---|---|---|---|
| ENCSR754DRC, H3K27ac | 7037214, 45 min, 42 GB | replicate 1 | 53.8 M | 20.0 % | 10.4 | 1.82, 1.30 | 33,604 | 16.2 % |
| | | replicate 2 | 55.8 M | 22.1 % | 10.0 | 1.89, 1.38 | 29,846 | 14.1 % |
| | | control ENCSR124KQG | 47.8 M | 22.2 % | 3.7 | | | |
| ENCSR962OTG, H3K4me3 | 7037215, 46 min, 43 GB | replicate 1 | 61.4 M | 18.2 % | 15.9 | 1.52, 1.82 | 19,786 | 55.0 % |
| | | replicate 2 | 52.3 M | 18.4 % | 15.3 | 1.51, 1.82 | 19,780 | 51.8 % |
| | | control ENCSR175HRD | 54.6 M | 18.9 % | 2.6 | | | |
| ENCSR682BFG, H3K4me1 | 7037216, 41 min, 42 GB | replicate 1 | 43.6 M | 30.7 % | 1.7 | 1.48, 2.39 | 121,526 | 35.4 % |
| | | replicate 2 | 47.8 M | 22.3 % | 1.7 | 1.75, 2.77 | 121,163 | 35.2 % |
| | | control ENCSR201VAH | 45.5 M | 34.8 % | 2.5 | | | |
| ENCSR863PSM, H3K4me1 | 7037217, 41 min, 42 GB | replicate 1 | 44.9 M | 7.3 % | 1.3 | 1.43, 6.95 | 186,807 | 60.1 % |
| | | replicate 2 | 42.6 M | 10.3 % | 1.3 | 1.41, 7.49 | 173,812 | 58.3 % |
| | | controls ENCSR455AFK, 1 and 2 | 67.2 M, 69.0 M | 6.9 %, 4.4 % | 1.1, 1.1 | | | |

Our common peaks of both replicates beside ENCODE's, chromosomes 1 to 22 and X, any overlap counts; in brackets the level of chance:

| Experiment | Peaks of ENCODE | Ours, theirs | Ours that ENCODE has | ENCODE's that we have |
|---|---|---|---|---|
| ENCSR754DRC | ENCFF916FML, the default set | 24,997, 42,348 | 99.3 % (6.0 %) | 64.0 % (3.9 %) |
| ENCSR754DRC | ENCFF226JTA, replicated | 24,997, 41,676 | 99.3 % (6.0 %) | 64.9 % (3.9 %) |
| ENCSR962OTG | ENCFF867WVM, the default set | 18,795, 21,537 | 99.1 % (5.8 %) | 90.1 % (5.2 %) |
| ENCSR962OTG | ENCFF811BQV, replicated | 18,795, 21,534 | 99.2 % (5.8 %) | 90.1 % (5.2 %) |
| ENCSR682BFG | ENCFF930MKV, replicated, the default set | 99,806, 147,982 | 94.9 % (20.4 %) | 92.7 % (17.9 %) |
| ENCSR863PSM | ENCFF925SGK, a default set | 133,333, 146,191 | 95.4 % (29.0 %) | 90.5 % (27.6 %) |
| ENCSR863PSM | ENCFF877ELZ, replicated | 133,333, 142,086 | 96.2 % (28.7 %) | 93.6 % (27.9 %) |

- **What we lack are ENCODE's weak peaks.** Its default set in five equal groups, the strongest first, and the share of each that we have: H3K27ac 100.0, 99.6, 82.4, 31.5 and 6.4 %, H3K4me3 100.0, 100.0, 100.0, 99.9 and 50.7 %.
  The median p-value of the weakest group is 10^-4.3 for H3K27ac. We keep peaks at a false discovery rate of 1 %; ENCODE starts from a looser list and keeps what its replicates or halves of them agree on.
- Both controls have peaks of their own, mostly at the same places: 57 % of the peaks of ENCSR124KQG lie in ENCODE's peaks of H3K27ac. ENCODE uses the same controls.
- For H3K4me1 our peaks are broad and ENCODE's narrow, so several of theirs can lie in one of ours, and the level of chance is high. This mark lies beside the gene starts and not on them, so its low enrichment there is no fault.
- The coverage tracks were written, not compared with those of ENCODE.

## 2026-12-26 — ENCODE experiments for KronGenome (R20): RNA-seq, all three finished. With single reads the counts are right and TPM is not

`rna` at `bffb1ba`, 16 cores for each experiment.

| Experiment | Sample | Job, time, memory | Fragments | Unique | Assigned | Duplicates | Ribosomal | Exonic, intronic | Strandedness | Genes found |
|---|---|---|---|---|---|---|---|---|---|---|
| ENCSR619DQO, total RNA, single reads | ureter, one replicate | 7037142, 18 min, 23 GB | 47.4 M | 87.4 % | 49.7 % | 52.2 % | 0.1 % | 48.6 %, 49.3 % | reverse, 2.1 % forward | 21,691 |
| ENCSR701YIC, total RNA, pairs | motor neurons, replicate 1 | 7037219, 55 min, 56 GB | 52.4 M | 93.4 % | 37.5 % | 16.7 % | 0.1 % | 35.9 %, 58.8 % | measured: reverse, 5.7 % forward | 19,131 |
| | replicate 2 | the same | 43.1 M | 93.9 % | 38.6 % | 16.5 % | 0.1 % | 36.8 %, 58.5 % | measured: reverse, 4.7 % forward | 17,858 |
| ENCSR527JGN, polyA RNA, pairs | BLaER1 cells, 168 hours of treatment, replicate 1 | 7037218, 1 h 55 min, 42 GB | 157.4 M | 92.3 % | 88.1 % | 43.2 % | 1.2 % | 89.4 %, 9.3 % | reverse, 0.9 % forward | 19,264 |
| | replicate 2 | the same | 187.6 M | 93.5 % | 89.4 % | 35.4 % | 1.0 % | 90.1 %, 8.8 % | reverse, 1.0 % forward | 20,530 |

In the two experiments on total RNA half of the bases or more lie in introns, as is usual; in the polyA RNA 9 %. With single reads, copies are judged by their start alone, so the share of duplicates is too high.

Beside ENCODE's gene table (ENCFF392DSX, RSEM), 19,855 protein coding genes that both annotations have, TPM scaled again over these genes. SEQC sample A, an unrelated RNA, shows how much agreement means nothing:

| Against ENCSR619DQO of ENCODE | Rank correlation of the counts | Expressed genes within a factor of 2 in TPM | Within a factor of 1.25 |
|---|---|---|---|
| ours | 0.992 | 91.6 % | 25.3 % |
| SEQC A | 0.823 | 43.6 % | 15.4 % |

The same for the two replicates of ENCSR701YIC (ENCFF180GWL and ENCFF429KBV):

| Against ENCSR701YIC of ENCODE | Rank correlation of the counts | Expressed genes within a factor of 2 in TPM | Within a factor of 1.25 |
|---|---|---|---|
| ours, replicates 1 and 2 | 0.976, 0.976 | 90.7 %, 91.6 % | 69.2 %, 70.8 % |
| SEQC A | 0.834, 0.833 | 47.7 %, 47.4 % | 17.2 %, 16.9 % |

And for the two replicates of ENCSR527JGN (ENCFF694UYC and ENCFF113DKW, annotation V24), 19,611 genes:

| Against ENCSR527JGN of ENCODE | Rank correlation of the counts | Expressed genes within a factor of 2 in TPM | Within a factor of 1.25 |
|---|---|---|---|
| ours, replicates 1 and 2 | 0.995, 0.995 | 97.7 %, 98.1 % | 82.7 %, 84.2 % |
| SEQC A | 0.789, 0.797 | 40.1 %, 41.6 % | 14.7 %, 15.0 % |

- The largest differences of ENCSR527JGN are of two kinds. Overlapping or nearly equal genes get the reads of each other, such as EIF3CL (44 reads against 6,160). Other genes have the same reads but a higher TPM with us, such as GNAI3 (15,072 reads against 15,747, TPM 68 against 6.4):
  our newer annotation has shorter transcripts for them, and salmon gives most reads to those (GNAI3: 2,000 to 3,000 bases). It was not looked up which transcripts ENCODE's table used.

- **ENCSR701YIC is stranded, although ENCODE calls it `unstranded`.** Only 5 to 6 % of its reads lie on the strand of the gene; without strands it would be half. So `auto` was the right setting in the sheet.
  Among the largest differences are genes where ENCODE counts hundreds of reads and we none, such as ENSG00000251158 (1,241 against 0). That fits reads of a gene on the other strand, which ENCODE could not tell apart; it was not checked gene by gene.
- H4C12, a histone gene, has 4,899 reads with us and 19 at ENCODE in replicate 1. Why was not looked at.

- **TPM is wrong for genes with short transcripts.** EEF2 has 36,806 reads with us and 34,868 at ENCODE, but 10,605 TPM against 2,164. With single reads salmon cannot measure the length of the fragments and assumes 250 bases (`frag_length_source`: `prior`).
  A transcript shorter than that gets an effective length of some 10 bases, and a few hundred reads on it become thousands of TPM. 71 % of all TPM of this sample lies on transcripts with an effective length under 60 bases, and the typical gene is 28 % too low in return.
- TPM calculated again from salmon's reads per transcript, as a test of this: with the whole length instead of the effective one, 97.4 % of the genes are within a factor of 2, 79.1 % within 1.25, and EEF2 has 2,571. Without transcripts under 300 bases: 96.1 %, 64.2 % and 2,076.
- **Mended and run again** at `8fc10ab`, job 7041841, 18 min, a new folder: 96.7 % of the genes within a factor of 2, 68.5 % within 1.25, rank correlation of TPM 0.979, and EEF2 has 2,893 on the scale of the comparison, where it had 10,605. These are the numbers that the lead calculated beforehand.
  TPM is now divided by at least half the length of the transcript. The unrelated SEQC A stays at 43.6 % and 15.4 %. The counts did not change: EEF2 has 36,806 reads again.
- Paired reads are not touched by this: there the length is measured. In SEQC A, 3 % of TPM lies on transcripts with an effective length under 100 bases, here 82 %.
- The gene counts and the coverage tracks do not use this length. The tracks of all three experiments were not compared with ENCODE's.

## 2026-12-26 — ENCODE experiments for KronGenome (R20): eCLIP, as they finish

`ends` at `bffb1ba`, 8 cores for each experiment, two replicates and the size-matched input, K562 cells.

| Protein | Job, time, memory | Crosslinks counted, replicates 1 and 2 | Input | On the strand of the gene | Ribosomal |
|---|---|---|---|---|---|
| HNRNPA1, ENCSR154HRN | 7037137, 24 min, 46 GB | 9.5 M, 4.2 M | 10.6 M | 97.2 %, 97.0 % | 1.2 %, 1.3 % |
| U2AF1, ENCSR862QCH | 7037140, 23 min, 21 GB | 6.4 M, 5.7 M | 11.2 M | 97.2 %, 97.7 % | 1.7 %, 2.0 % |
| HNRNPC, ENCSR249ROI | 7037138, 53 min, 48 GB | 10.1 M, 32.9 M | 17.4 M | 97.6 %, 97.9 % | 3.3 %, 2.6 % |
| NCBP2, ENCSR484LTQ | 7037139, 59 min, 50 GB | 5.2 M, 10.0 M | 23.3 M | 96.9 %, 97.5 % | 1.5 %, 1.9 % |
| SRSF1, ENCSR321PWZ, **to be repeated** | 7037141, 64 min, 49 GB | 17.0 M, 14.5 M | 33.2 M | 97.8 %, 97.9 % | 7.3 %, 7.7 % |
| SRSF1, longer adapter in the sheet, **to be repeated** | 7037624, 35 min on 40 cores, 36 GB | 17.7 M, 14.9 M | 33.2 M | 97.0 %, 97.6 % | 7.3 %, 7.7 % |

Crosslinks with one place on chromosome 1, beside those in ENCODE's own alignments (jobs 7037289, 7037315, 7037313, 7037314 and 7037316, at most two and a half minutes each):

| Protein | Replicate, strand | ENCODE's places that we have too | Same count, of all places of both |
|---|---|---|---|
| HNRNPA1 | 1, plus | 97.0 % | 89.9 % |
| HNRNPA1 | 1, minus | 97.0 % | 90.1 % |
| HNRNPA1 | 2, plus | 97.5 % | 90.5 % |
| HNRNPA1 | 2, minus | 97.5 % | 90.7 % |
| U2AF1 | 1, plus | 97.2 % | 88.2 % |
| U2AF1 | 1, minus | 97.1 % | 88.2 % |
| U2AF1 | 2, plus | 97.4 % | 88.2 % |
| U2AF1 | 2, minus | 97.5 % | 88.8 % |
| HNRNPC | 1, plus | 95.9 % | 80.6 % |
| HNRNPC | 1, minus | 95.8 % | 80.4 % |
| HNRNPC | 2, plus | 96.4 % | 80.5 % |
| HNRNPC | 2, minus | 96.3 % | 80.5 % |
| NCBP2 | 1, plus | 97.7 % | 83.0 % |
| NCBP2 | 1, minus | 97.6 % | 83.1 % |
| NCBP2 | 2, plus | 98.0 % | 85.6 % |
| NCBP2 | 2, minus | 97.8 % | 85.8 % |
| SRSF1 | 1, plus | 90.2 % | 82.7 % |
| SRSF1 | 1, minus | 90.4 % | 82.7 % |
| SRSF1 | 2, plus | 91.7 % | 85.5 % |
| SRSF1 | 2, minus | 91.8 % | 85.7 % |
| SRSF1, longer adapter | 1, plus | 93.2 % | 86.4 % |
| SRSF1, longer adapter | 1, minus | 93.3 % | 86.5 % |
| SRSF1, longer adapter | 2, plus | 94.5 % | 88.8 % |
| SRSF1, longer adapter | 2, minus | 94.6 % | 89.0 % |

- **The motif sits where it should.** HNRNPA1 binds UAGGG. At the bases with three or more crosslinks of replicate 1, the second of its three Gs is hit 18 times more often than in the input (3.29 % against 0.18 %).
- The input of HNRNPA1 has 72 % duplicates and 64 % of its reads in several places, so its background is thinner than the number of its reads suggests.
- **Our tracks have signal at small RNA genes that ENCODE's do not have.** For U2AF1, replicate 2, minus strand, the counts of the two correlate with only r = 0.45. Ten places make 85 % of the squared
  difference, and ENCODE has nothing there; most lie in genes of the U1 snRNA (RNVU1). In all small RNA genes of the chromosome we count 3,557 crosslinks, ENCODE 1,301. Without these genes and one place in an intron of
  ZBTB40, r is 0.89. ENCODE's protocol takes out reads that fit repeats before it aligns, which is the likely reason; that was not tested here. Whoever uses the tracks may want to leave these genes out.
- U2AF1 binds the end of introns: at bases with three or more crosslinks of replicate 1, TTCAG lies within 10 bases of 4.9 %, in the input of 1.6 %.
- HNRNPC binds runs of U. At bases with three or more crosslinks of replicate 1, TTTTT lies within 10 bases of 63.9 %, in the input of 4.8 %.
- For HNRNPC we count 13 % more crosslinks than ENCODE on this chromosome, at 11 to 12 % more places. The counts correlate with r = 0.66 to 0.89, lowest in replicate 1, minus strand. Whether the small RNA genes are the reason here too was not looked at.
- NCBP2 binds the cap and has no motif, so there is no motif check. Its crosslinks are not more frequent within 50 bases of an annotated start than those of the input (9.1 % and 9.9 % against 10.7 %). Its replicate 1 is thin: 89 % of the reads are duplicates and 5.2 million crosslinks are left. We count 12 to 16 % more than ENCODE on chromosome 1; the counts correlate with r = 0.74 to 0.87.
- **SRSF1 loses short fragments, because only a part of its adapter is cut.** It is the only experiment here with single reads. In both replicates the reads end in two random bases, `GATATCGA` and then the usual `AGATCGGAAG`.
  `ends` cuts from `AGATCGGAAG` on, so ten bases stay and the read does not align. `GATATCGA` is in 21.7 % and 18.0 % of the raw reads of the samples, but in 0.2 % and 0.4 % of those of the two input files (the first three million reads of each).
  So the input keeps its short fragments and the samples do not, which also bends the ratio of the two. How it was found (job 7037567, replicate 1, the first 50 million bases of chromosome 1): 7.2 % of ENCODE's reads there lie at places we lack.
  Of these, 89 % are in our file but did not align, and 36 % of those have exactly ten bases more than at ENCODE. In at least 73 % the extra bases begin with two random ones and `GATATC`, often with a piece of the usual adapter after them. The summary step of that job failed by a mistake in its script, and was done again from its saved tables.
  The barcode of 10 bases at the start of the read is right: the places agree to the base. The repeat with the longer adapter in the sheet is 7037624, the comparison 7037854.
- **The longer adapter alone is not enough.** The repeat has 93 to 95 % of ENCODE's places instead of 90 to 92 %. Some reads hold a second adapter behind the first. The whole adapter of 42 bases does not fit at the first copy then, so the cut comes too late or not at all;
  ENCODE cuts twice for this reason. `fasterp` itself does what it should: on made-up reads it finds the adapter with one or two wrong bases. How many reads still hold a piece of adapter after the cut, first 400,000 reads of replicate 1:

  | Cut | Still with a piece of adapter |
  |---|---|
  | `AGATCGGAAG...`, 34 bases, as `ends` does | 22.1 % |
  | `GATATCGAAGATCGGAAG...`, 42 bases, as in the repeat | 6.6 % |
  | `GATATCGAAGATCGGAAG`, 18 bases | 4.1 % |
  | this, then `AGATCGGAAG` | 1.4 % |
  | `AGATCGGAAG`, then `GATATCGA` | 0.1 % |

  In the input, the 34 bases leave a piece on 1.1 %, the first 10 of them alone on 0.2 %. The price of the last way: 8 bases with one error allowed also occur by chance, so some reads are cut that hold no adapter; how many was not measured. The two random bases before `GATATCGA` stay on in all of these.

## 2026-12-26 — all four PRO-cap experiments of R20 have a random barcode of 6 bases in both reads

One million pairs of each, adapters cut, aligned to the human genome: how many bases at the start of a read do not fit. Jobs 7036742, 7036797, 7037143 and 7037144.

| Experiment | Read 1: 6 bases do not fit | Read 2: 6 bases do not fit |
|---|---|---|
| ENCSR100LIJ | 66.3 % | 59.7 % |
| ENCSR046BCI | 65.9 % | 59.8 % |
| ENCSR799DGV | 66.6 % | 62.0 % |
| ENCSR935RNW | 66.7 % | 60.1 % |

Most other reads have 4 or 5 such bases, as expected when the last bases of the barcode fit by chance. The runs wait until `ends` can take a barcode from both reads.

## 2026-12-26 — ENCODE experiments for KronGenome (R20): ATAC-seq, as they finish

`chromatin` at `bffb1ba`, 16 cores for each experiment, reads from ENCODE with their checksums. The table grows with each run.

| Experiment | Sample | Job, time, memory | Fragments kept | Mitochondrial | Duplicates | Enrichment at gene starts | Peaks | Fragments in peaks |
|---|---|---|---|---|---|---|---|---|
| ENCSR487QSB | GM18907, one replicate | 7036738, 33 min, 51 GB | 87.5 M | 2.6 % | 14.1 % | 9.6 | 126,512 | 23.8 % |
| ENCSR628PLS | GM18861, one replicate | 7036739, 15 min, 41 GB | 38.2 M | 6.5 % | 7.0 % | 10.7 | 117,996 | 26.0 % |
| ENCSR814RGG | ureter, one replicate | 7036741, 54 min, 76 GB | 149.2 M | 5.9 % | 8.3 % | 9.5 | 155,505 | 16.1 % |
| ENCSR325NFE | bile duct tissue female child (16 years), one replicate | 7036740, 2 h 12 min, 95 GB | 365.1 M | 4.2 % | 18.9 % | 8.2 | 245,795 | 18.9 % |
| ENCSR410DWV | motor neurons, replicate 1 | 7037068, 1 h 23 min, 95 GB | 149.9 M | 1.4 % | 26.9 % | 15.5 | 325,953 | 69.7 % |
| | replicate 2 | the same | 140.1 M | 1.3 % | 25.9 % | 15.5 | 317,936 | 69.3 % |

Compared with the peaks that ENCODE published for the same experiment, chromosomes 1 to 22 and X, any overlap counts; in brackets the level of chance:

| Experiment | Peaks of ENCODE | Ours that ENCODE has | ENCODE's that we have |
|---|---|---|---|
| ENCSR487QSB | ENCFF903NSQ, the default set | 86.8 % (5.4 %) | 95.1 % (6.1 %) |
| ENCSR487QSB | ENCFF966KNT, IDR, the strict set | 53.5 % (3.7 %) | 98.9 % (7.0 %) |
| ENCSR628PLS | ENCFF439KAX, the default set | 88.1 % (4.6 %) | 92.6 % (4.9 %) |
| ENCSR628PLS | ENCFF610BYY, IDR, the strict set | 48.8 % (2.8 %) | 99.0 % (5.7 %) |
| ENCSR814RGG | ENCFF977CYH, the default set | 78.0 % (5.8 %) | 89.6 % (6.9 %) |
| ENCSR814RGG | ENCFF863FLJ, IDR, the strict set | 39.9 % (3.3 %) | 98.7 % (8.3 %) |
| ENCSR325NFE | ENCFF201LZO, the default set | 59.4 % (7.0 %) | 96.4 % (11.5 %) |
| ENCSR325NFE | ENCFF822PFF, IDR, the strict set | 30.7 % (4.2 %) | 98.8 % (13.4 %) |
| ENCSR410DWV, common peaks | ENCFF610SOB, replicated, the default set | 66.6 % (10.4 %) | 99.0 % (15.8 %) |
| ENCSR410DWV, common peaks | ENCFF794FOV, IDR, the strict set | 44.6 % (7.8 %) | 99.2 % (17.6 %) |

**In the deep experiments we call more peaks than ENCODE**, 1.8 times as many for ENCSR325NFE (365 million fragments) and 1.6 times for ENCSR410DWV. The additional ones are the weaker ones. Our peaks in five equal groups, the strongest first, and the share of each that lies in ENCODE's default set:
ENCSR325NFE 99.4, 96.1, 68.0, 25.3 and 8.0 %, ENCSR410DWV 99.3, 98.1, 92.8, 36.6 and 6.2 %. In ENCSR410DWV these are no noise: each of our 288,160 common peaks is there in both replicates, and the weakest group still has a median of 3.3 times the background.
ENCSR325NFE has one replicate only, so there nothing can be said about its weak peaks. This shows that the two pipelines agree, not which one is right. The coverage tracks were written but not compared with those of ENCODE.

## 2026-12-26 — the released DeepVariant does not reach Google's challenge entry either, even with Google's own alignment

DeepVariant 1.0.0, the version that the entry names, from Google's image, on Google's own alignment of the challenge genome HG002; chromosome 20, against the official truth. Jobs 7036950 (image), 7036951 (12 min 20 s on
16 cores) and 7036953 (comparison).

| Chromosome 20 | Single bases: missed | false | Insertions and deletions: missed | false |
|---|---|---|---|---|
| `dna` as it is, DeepVariant 1.10.0 on our alignment | 322 | 44 | 68 | 23 |
| Google's alignment, DeepVariant 1.10.0 | 325 | 44 | 67 | 22 |
| Google's alignment, DeepVariant 1.0.0 | 334 | 48 | 61 | 21 |
| Google's entry | 278 | 31 | 50 | 20 |

The entry was then set beside the run of 1.0.0, place by place, at the 103,818 variants that passed in both:

| The same in both | Share of the places |
|---|---|
| Depth, and reads for each allele | 100.0 % |
| Genotype | 99.4 % |
| Quality of the genotype | 6.0 % |

- **Measured:** the entry was made from the same reads in the same alignment, and still the network gave other answers. So the version of DeepVariant is not the cause of the gap, and neither is any step of ours.
- **Likely, not proven:** the entry used another network than the one that was released with 1.0.0. The description of the entry says only "bwa mem" and "DeepVariant 1.0".
- **What follows:** `dna` is as good as the DeepVariant that Google gives out. The entry cannot be reached by changing our steps.
- DeepVariant 1.0.0 cannot read our CRAM files, which have version 3.1 (job 7036952 failed). The same run on our own alignment, from a BAM file, was cancelled before it began, since it could not change the answer.

## 2026-12-26 — after the fixes, every pipeline and the building of a reference continue after a sudden kill

The test of the entry below again, at `f59c57a`, on 8 cores: now both stages, `first` and `inputs` (reads and alignments as input), each killed up to seven times. Then a finished alignment was cut in half and the
same command repeated. The reads of the repaired file were compared, sorted, with those of a run that nobody disturbed. Jobs 7036506 to 7036512.

| Pipeline | Kills | The normal check after the kills | The alignment cut in half | Time |
|---|---|---|---|---|
| `dna` | 14 | passed | made again, same reads | 33 min |
| `nanopore` | 14 | passed | **the first repeat fails**, as before | 25 min |
| `rna` | 14 | passed | made again, same reads | 5 min 29 s |
| `chromatin` | 14 | passed | made again, same reads | 8 min |
| `contacts` | 6 | passed | made again, same reads | 2 min 36 s |
| `ends` | 14 | passed | made again, same reads | 3 min 17 s |
| `methylation` | 11, one of them while its reference was built | passed | made again, same reads | 2 min 30 s |

- **`nanopore` again at `25e41d2`, with a new repair**, job 7041651, 17 min, 6 GB: both stages passed after the kills, and the alignment cut in half was made again at the first repeat. Its 9,417 lines hold the same reads as three undisturbed runs on the same data,
  names, flags, positions, sequences and qualities. The normal check of the repaired folder passes too. This was the last pipeline with an open fault in this test.
- **`reference`** was killed on purpose at the moment when an index file appeared, at three places. The repeat worked each time, and all index files are the same as those of an undisturbed build. In the seven jobs the
  small reference was mostly finished before the kill came, so only `methylation` tested it there.
- **No temporary folder of a killed step was left** in any of the seven.
- The size of a CRAM file differs from run to run, here by up to 4 %, so it says nothing about the reads.
- For `contacts`, the undisturbed reads are those that the first round was compared with. Read names, flags, positions, sequences and qualities were compared, not the tags.
- Not tested: `fetch`, steps as jobs of their own, damage that keeps the size of a file, and a damaged file that no later step reads.

## 2026-12-26 — ENCODE PRO-cap for KronGenome (R22), all four finished: the starts lie on the same bases as ENCODE's

`ends` at `25e41d2`, `umi` = `both-6`, adapters TGGAATTCTCGGGTGCCAAGG and GATCGTCGGACTGTAGAACTCTGAACG, 16 cores for each experiment.

| Experiment | Job, time, memory | Replicate | Reads | Starts counted | Copies by the barcode | Near known starts | On the right strand | Ribosomal |
|---|---|---|---|---|---|---|---|---|
| ENCSR100LIJ, Caco-2 | 7041625, 19 min, 18 GB | 1 | 27.3 M | 19.9 M | 17.8 % | 56.8 % | 86.7 % | 1.0 % |
| | | 2 | 33.5 M | 23.7 M | 19.9 % | 56.1 % | 86.7 % | 1.5 % |
| ENCSR046BCI, A673 | 7041624, 30 min, 22 GB | 1 | 44.8 M | 26.4 M | 32.5 % | 55.7 % | 88.0 % | 0.2 % |
| | | 2 | 37.1 M | 11.9 M | 39.5 % | 54.2 % | 89.5 % | 9.8 % |
| ENCSR935RNW, Calu3 | 7041627, 18 min, 19 GB | 1 | 27.2 M | 20.1 M | 17.8 % | 57.2 % | 86.5 % | 0.4 % |
| | | 2 | 36.9 M | 26.8 M | 18.8 % | 55.7 % | 86.7 % | 0.1 % |
| ENCSR799DGV, MCF 10A | 7041626, 43 min, 29 GB | 1 | 84.0 M | 49.4 M | 33.8 % | 56.1 % | 84.8 % | 0.3 % |
| | | 2 | 74.4 M | 41.0 M | 36.6 % | 55.5 % | 85.5 % | 0.5 % |

Beside ENCODE's tracks of unique reads, chromosome 1, by `scripts/compare_ends.py`; correlation over all bases with a count in one of the two:

| Experiment | Replicate | Plus, minus strand | Highest when our starts are moved by 1 or 2 bases | Our starts for 100 of ENCODE's |
|---|---|---|---|---|
| ENCSR100LIJ | 1 | 0.960, 0.981 | 0.31 | 96 |
| | 2 | 0.954, 0.982 | 0.37 | 97 |
| ENCSR046BCI | 1 | 0.943, 0.976 | 0.37 | 98 |
| | 2 | 0.909, 0.983 | 0.54 | 98 |
| ENCSR935RNW | 1 | 0.961, 0.979 | 0.30 | 97 |
| | 2 | 0.957, 0.974 | 0.30 | 97 |
| ENCSR799DGV | 1 | 0.963, 0.971 | 0.27 | 142 |
| | 2 | 0.966, 0.975 | 0.25 | 157 |

ENCODE has two or three sets of tracks for each replicate. For ENCSR100LIJ the sets of 2022 and 2025 are nearly the same and give the same correlations.

ENCSR935RNW has two sets that give the same correlations. For ENCSR046BCI the newest set, of 2025, is the one in the last column; the sets of 2022 hold only 41 to 66 % as many starts as ours, but on the same bases.

ENCSR799DGV has only sets of 2022, two for each replicate; the larger one is in the table, so we have more starts. Each replicate of ENCSR799DGV and ENCSR046BCI was sequenced twice, and the two sets of 2022 together hold 106 to 111 % of our starts.
That fits one set for each sequencing, with some copies counted in both; it was not looked up at ENCODE.

**Replicate 2 of ENCSR046BCI is weaker:** only 49.5 % of its read pairs align at one place, against 86.2 % in replicate 1, and 38.6 % do not align at all. More of it is ribosomal, 9.8 % against 0.2 %, and its trimmed reads are longer. Why the 38.6 % do not align was not found out. Its starts still agree with ENCODE's.

**Weak experiments (R23), not possible:** ENCODE does not open the reads of these histone experiments to the public: ENCSR372OTD, ENCSR492PXH, ENCSR559CSJ, ENCSR588WOD, and two that were added for them, ENCSR817QHX and ENCSR884EVT. Of this kind only ENCSR561MYM can be run so far.

**The weak CAGE experiments need `trim1` and `adapter1` in the sheet.** Nine files of 51 bases, one million reads each: three bases of a barcode and `CAGCAG` stand before the RNA in 100 % of the reads (88 % in one file, ENCFF000UHT), and `TCGTATGCCGTCTTC` behind it in 80 to 97 %. The RNA between them is mostly 26 or 27 bases long.
`fetch` leaves both columns empty, and then every start would be nine bases off or the read lost. The run has `trim1` = 9 and `adapter1` = `TCGTATGCCGTCTTCTGCTTG`.
The base qualities of all nine CAGE files are on the old scale (64 instead of 33). No step was seen to fail on it, but the qualities in our files will be 31 too high.

**The weak DNase-seq experiments and FOXP2 (ENCSR000BGB) cannot be run with `chromatin` yet: their reads are too short.** Looked at before the runs, so no result was lost:

- Four of the five DNase-seq experiments have 20 or 21 bases of DNA and then the linker `TCGTATGCC...`, in 97 to 99 % of the reads. The files of the fifth, ENCSR000EJI, have 20 bases. FOXP2 has 25 in both replicates and the input.
- **`bwa-mem3` reports nothing with a score under 30, so no read shorter than 30 bases can align.** Tested with 4,000 reads of each length, exact copies of chromosome 21, on an index of that chromosome:

| Length of the read | Aligned, as we run it | Aligned with `-T 20` | Of these with a mapping quality of 30 or more |
|---|---|---|---|
| 20 | 0 | 4,000 | 0 |
| 25 | 0 | 4,000 | 3,210 |
| 30 | 4,000 | 4,000 | 3,179 |
| 36 | 4,000 | 4,000 | 3,277 |

- `fasterp` does not find this linker by itself: 0 of 400,000 reads were cut in ENCFF000SRP and in the CAGE file ENCFF000TZA. The sheet of `chromatin` has no column for an adapter.
- In ENCFF000SHL all of the first 400,000 reads were thrown away: the sequencer wrote N behind the 35th base, in the linker, and that is too many N for `fasterp`. After cutting the linker first they would stay.
- The four other TF ChIP-seq experiments have reads of 36 bases. They wait too, since two errors in such a read are enough to lose it. Their job was cancelled before it began.

## 2026-12-26 — `dna` on the last seven UK genomes: plausible, no truth set; one has shorter reads and fewer insertions and deletions

Commit `f59c57a`, reads of the Personal Genome Project UK, 16 cores each. All steps ran without a stop where nothing else is said. The last four columns are for chromosome 20.

| Genome, reads | Job, time, memory | Depth | Aligned | Copies of X, Y; sheet | Structural variants, whole genome | Single bases | Insertions and deletions | Transitions per transversion | Two different alleles per two equal ones |
|---|---|---|---|---|---|---|---|---|---|
| uk174659, ERR1726431 | 7037028, 6 h 30 min, 86 GB | 34.3 | 99.4 % | 1.01, 1.01; XY | 17,629 | 83,634 | 19,127 | 2.06 | 1.89 |
| uk481F67, ERR1726433 | 7037029, 6 h 59 min, 107 GB | 29.1 | 99.3 % | 1.00, 0.98; XY | 17,922 | 103,267 | 22,379 | 2.08 | 1.70 |
| uk33D02F, ERR1726428 | 7037030, 6 h 35 min, 112 GB | 30.2 | 99.7 % | 1.99, 0.00; XX | 17,018 | 87,465 | 19,220 | 2.07 | 1.64 |
| uk0C72FF, ERR1726429 | 7037027, 7 h 50 min, 113 GB | 29.8 | 99.6 % | 1.00, 0.95; XY | 16,447 | 82,882 | 18,676 | 2.08 | 1.68 |
| uk1097F9, ERR1726430 | 7037031, 6 h 57 min, 114 GB | 37.4 | 99.5 % | 1.01, 1.02; XY | 17,725 | 85,357 | 19,612 | 2.05 | 1.81 |
| uk85AA3B, ERR1726432 | 7037032, 6 h 55 min, 114 GB | 36.2 | 99.3 % | 1.96, 0.00; XX | 17,872 | 83,448 | 19,188 | 2.05 | 1.51 |
| uk4CA868, ERR1762066, **reads of 100 bases** | 7037033, 5 h 58 min, 114 GB | 40.3 | 99.9 % | 1.01, 0.92; XY | 11,076 | 84,149 | 14,920 | 2.10 | 1.65 |

**uk4CA868 must not be compared with the others in insertions, deletions and structural variants.** Its single bases are normal, but it has about a fifth fewer insertions and deletions and a third fewer structural variants. It is another kind of library: reads of 100 bases instead of 150, fragments of 315 instead of 420 to 440.
Insertions and deletions on chromosome 20, by the run of equal bases that they lie in:

| Run of equal bases | uk4CA868 | uk0C72FF | uk1097F9 |
|---|---|---|---|
| 1 to 3 | 7,729 | 8,316 | 8,741 |
| 4 to 7 | 1,305 | 1,402 | 1,430 |
| 8 to 11 | 1,788 | 1,761 | 1,891 |
| 12 or more | 3,224 | 4,894 | 5,283 |
| Places with two different alleles beside the reference, all runs | 781 | 2,127 | 2,084 |

- Most of the loss is in runs of 12 or more, which a short read spans less often. No reads with insertions or deletions went missing: at places with one changed copy, half of the reads show the change (0.50), as in the other two.
- The library also covers regions rich in G and C less: 0.74 of the mean where 60 to 79 % of the bases are G or C, the others 0.99 and 1.01. Whether the short reads or the making of the library cost more was not separated.
- The first idea, that long insertions are lost more than short ones, was wrong: every length is down by 24 to 30 %.

uk481F67 has 23 % more single bases on chromosome 20 than uk174659. People with African ancestry have about that many more, but the ancestry of this person was not looked up.

The calls were not compared with those that the project itself published.

## 2026-12-26 — `dna` on the third and fourth UK genomes, uk740176 and uk2E2AAE: finished and plausible, no truth set

Commit `7f8cd93`, reads ERR1726427 (uk740176) and ERR1726425 (uk2E2AAE) of the Personal Genome Project UK. Jobs 7034267, 6 h 27 min, and 7034266, 8 h 36 min, both without a stop; 16 cores, 114 GB of memory at most.

| | uk740176 | uk2E2AAE | uk2DF242 | uk35C650 |
|---|---|---|---|---|
| Mean depth | 34.7 | 45.6 | 33.5 | 31.0 |
| Single bases on chromosome 20 | 88,212 | 80,807 | 84,999 | 82,726 |
| Insertions and deletions on chromosome 20 | 19,926 | 18,513 | 19,439 | 18,595 |
| Transitions per transversion | 2.06 | 2.08 | 2.08 | 2.10 |
| Two different alleles per two equal ones | 1.76 | 1.54 | 1.77 | 1.65 |
| Structural variants, whole genome | 17,544 | 19,563 | 17,404 | 16,008 |

99.4 and 99.3 % of the reads are aligned; both have 1.98 copies of X and 0.00 of Y, as the sheet says XX. uk2E2AAE has the fewest single bases on chromosome 20 although it was read deepest, and fewer places with two different alleles. That was not looked into;
one chromosome differs much between people. The calls were not compared with those that the project itself published.

| Time with 16 cores | uk740176 | uk2E2AAE |
|---|---|---|
| Alignment | 1 h 6 min | 1 h 36 min |
| Structural variants | 27 min | 35 min |
| DeepVariant | 4 h 48 min | 6 h 14 min |
| All | 6 h 27 min, 103 core hours | 8 h 36 min, 138 core hours |

The time grows with the depth: 3.0 core hours for each unit of depth in both. The first two genomes took 135 and 146 core hours with 32 cores, or 4.4 for each unit of depth, each with one stop by the time limit, which costs the part that was being worked on.
So 16 cores for each genome use the processors at least as well as 32. The limit of 10 hours is enough up to a depth of about 53.

## 2026-12-26 — `dna` on the second UK genome, uk2DF242: finished and plausible, no truth set

Commit `7f8cd93`, reads ERR1726426 of the Personal Genome Project UK. Jobs 7034271, stopped by its limit of 3 hours, and 7034272, 1 h 34 min; 32 cores, 111 GB of memory at most. The third job, 7034273, had nothing to do.

| | uk2DF242 | uk35C650, the first one |
|---|---|---|
| Single bases on chromosome 20 | 84,999 | 82,726 |
| Insertions and deletions on chromosome 20 | 19,439 | 18,595 |
| Transitions per transversion | 2.08 | 2.10 |
| Two different alleles per two equal ones | 1.77 | 1.65 |
| Structural variants, whole genome | 17,404 | 16,008 |

Mean depth 33.5, 99.3 % of the reads aligned; 0.99 copies of X and 1.01 of Y, as the sheet says XY. The calls were not compared with those that the project itself published.

## 2026-12-26 — the gap to Google's entry does not come from our steps, and re-alignment has to stay

Chromosome 20 of the challenge genome HG002, reads of 150 bases, against the official truth. One thing was changed at a time. Calls: jobs 7035793, 7035800, 7035878; comparisons 7035794, 7035801, 7035879.

| Chromosome 20 | Single bases: missed | false | Insertions and deletions: missed | false |
|---|---|---|---|---|
| `dna` as it is, DeepVariant 1.10.0 | 322 | 44 | 68 | 23 |
| Small model off, all places to the large network | 322 | 44 | 68 | 23 |
| Google's own alignment of these reads, our DeepVariant | 325 | 44 | 67 | 22 |
| Without re-alignment of the reads | 338 | 61 | 101 | 37 |
| Google's entry, DeepVariant 1.0 | 278 | 31 | 50 | 20 |

- **Not the cause:** trimming (entry below), our aligner and marking of duplicates, the small model. The version of DeepVariant is the remaining suspect: 1.0.0 is being run on both alignments.
- **Re-alignment** saves a third of the time on reads of 250 bases with almost no loss (docs/VALIDATION.md), but on reads of 150 bases half as many insertions and deletions again are missed. Its time was not measured here.

## 2026-12-26 — all seven pipelines continue after a sudden kill, but building a reference does not

The simulated test `first` of each pipeline at `84f61d4`, on 8 cores. Every run was killed with all its processes up to seven times, after 2 to 14 seconds, and started again. Then a finished alignment was cut in
half and the same command repeated. Jobs 7036322 to 7036328, 7036409, 7036410 and 7036504.

| Pipeline | The normal check after the kills | The alignment cut in half |
|---|---|---|
| `rna`, `contacts` | passed | noticed and made again; the reads are the same as in earlier undisturbed runs |
| `chromatin`, `dna` | passed | noticed and made again; the check passes again |
| `ends`, `methylation` | passed | noticed and made again; the check was not repeated |
| `nanopore` | passed | noticed, but the first repeat failed and only the second made it again; then the check passes |

- **`reference` cannot continue** if it was killed while bwa-mem3 builds an index: the next attempt stops with "output exists: ref.fa.pac; use --force". It concerns `bwa_mem3` and `mito`. With `--force` the files are
  the same as those of an undisturbed build. The runs of `dna` and `nanopore` above had a reference that was not killed. Until it is mended: delete the files that the message names, or the folder `mito`.
- **`nanopore`**: the step that phases needs the untagged alignment, a temporary file that is gone by then.
- **Temporary folders of killed steps stay** in the folder for temporary files; nothing removes them.
- Not tested: alignments as input, `fetch`, steps as jobs of their own, damage that keeps the size of a file, and a damaged file that no later step reads.

## 2026-12-26 — mako sorts more than twice as fast as `samtools sort`

The reads of chromosomes 1 and 2 of the challenge genome HG002, 136 million records in the order of their names, were sorted by position. Both programs had 16 threads and 4 GB of memory, so both had to use the disk,
and wrote without compression. Job 7035792.

| Program | First time | Second time |
|---|---|---|
| mako | 76 s | 76 s |
| `samtools sort` | 172 s | 180 s |

The chromosomes and positions are in the same order in both files. Not measured: the gain within `dna`, where mako sorts while the aligner is still running.

## 2026-12-26 — `dna` without trimming: not the reason for the gap to Google's entry

The challenge reads of HG002 were aligned once more by the scripts of the run above, but without fasterp, and called on chromosome 20 with DeepVariant 1.10.0. Job 7034938, 37 min on 32 cores; comparison
7034939.

| Chromosome 20 | Single bases: missed | false | Insertions and deletions: missed | false |
|---|---|---|---|---|
| `dna` as it is | 322 | 44 | 68 | 23 |
| Without trimming | 325 | 44 | 67 | 25 |
| Google's entry | 278 | 31 | 50 | 20 |

At the 71 places that only `dna` misses, Google's published alignment of these reads and ours are nearly the same: 1,392 and 1,326 reads, with nearly the same mapping quality. Google's reference has the same sequences.

## 2026-12-26 — simulated test of `contacts` at main: passed

Commit `d42a37a`, job 7030507 on `test`, 8 cores, 4 min 27 s, 3 GB of memory. The stages `first`, `inputs` and `broken` passed. In `broken` three errors are put in on purpose, in the pairing, the duplicates and
the enzyme, and the check has to notice each; it did.

## 2026-12-25 — `dna` beside five teams of the precisionFDA Truth Challenge V2, on the same reads

`dna` ran on the challenge's Illumina reads of HG002 (35x, 31x usable) in job 7030293, 3 h 37 min on 32 cores. Its calls and the calls that five teams submitted in 2020 went through the same
script, `scripts/validate_variants.py` at `92ee9a6`: truth set 4.2.1, chromosomes 1 to 22, trusted regions. Jobs 7033645, 7034059, 7034060, 7030303 to 7030305.

| Calls | Single bases: missed | false | F1 | Insertions and deletions: missed | false | F1 |
|---|---|---|---|---|---|---|
| DRAGEN (W607K) | 11,294 | 6,140 | 0.9974 | 1,662 | 1,237 | 0.9973 |
| Roche (60Z59) | 18,511 | 265 | 0.9972 | 5,000 | 1,787 | 0.9936 |
| Sentieon (KXBR8) | 17,644 | 1,211 | 0.9972 | 2,449 | 903 | 0.9968 |
| Google, DeepVariant 1.0 (S7K7S) | 18,271 | 3,087 | 0.9968 | 2,396 | 1,010 | 0.9968 |
| **`dna`, DeepVariant 1.10** | 20,325 | 3,633 | 0.9964 | 3,446 | 1,109 | 0.9957 |
| GATK (Genetalks, UYMUW) | 26,507 | 31,485 | 0.9914 | 5,334 | 4,643 | 0.9907 |

The teams' scores agree with their published ones, which used version 4.2 of the truth set, to within 0.0001. So the script is not the reason for our place.

`dna` is behind Google's own entry, which used BWA-MEM and an older DeepVariant. On chromosome 20 it misses 71 single bases that Google's entry finds, and finds 27 that Google's misses. Of the 71, 31 are in our
DeepVariant output as `NoCall`, 10 are there as passed calls that did not count as right, 1 is called as reference, and 29 have no record at that position. Why is not known. Not tested: which step before
DeepVariant, or which version of it, makes the difference. One person only, and one on whom DeepVariant was trained.

## 2026-12-25 — DeepVariant's fast mode on chromosome 20: the same calls

DeepVariant 1.10.0, image for graphics cards, one RTX 2080 Ti and 30 processes, on the aligned reads of the challenge run above. Job 7034633: 209 s for chromosome 20, card busy 26 % of the time. In the first try,
job 7034363, the search for candidates ended after 172 s and the network 2 s later. That try failed in the last step, through a file name in the test's own script.

All 200,253 records have the same place, alleles, filter and genotype as in the calls of the default mode, so the accuracy is the same: 322 single bases missed and 44 false, 68 insertions and deletions
missed and 23 false. The default mode was not timed on this chromosome and computer.

The whole genome, in the same job, hung and was cancelled after an hour: the network's process ended after 8 seconds with "Wrote 0 examples", before a picture had arrived, and the 30 other processes waited for it.
Why it did not wait is not known. It is not repeated: Anton wants short tests, and the lead's measurement on chromosome 20 of HG003, 16 cores without a card, gave 607 s for the fast mode and 611 s for the default.

## 2026-12-25 — `nanopore` on chromosome 20 of HG002 with the depth limit: the missed variants are found

Commit `202479d`, job 7029355, 3 h 14 min on 16 cores, 47 GB of memory; the whole pipeline. Compared with the truth by job 7034713.

| Variants, chromosome 20 | Missed before, no limit | Missed now | False now | Recall | Precision | F1 |
|---|---|---|---|---|---|---|
| Single bases | 2,138 | 31 | 46 | 0.9996 | 0.9994 | 0.9995 |
| Insertions and deletions | 1,176 | 866 | 611 | 0.9231 | 0.9459 | 0.9343 |

These are the numbers that the variant step alone had given. The longest steps were the small variants, 94 min, and the tandem repeats, 73 min.

## 2026-12-25 — `dna` on the first UK genome, uk35C650: finished and plausible, no truth set

Commit `7f8cd93`, reads ERR1726424 of the Personal Genome Project UK. Jobs 7028242, stopped by its limit of 3 hours, and 7028243, 1 h 13 min; 32 cores, 106 GB of memory at most. The five
finished parts of DeepVariant were kept. All steps ran.

No truth is known for this person, so the calls were only set beside those of the checked genomes:

| | uk35C650 | HG002 | HG003 | HG004 |
|---|---|---|---|---|
| Single bases on chromosome 20 | 82,726 | 88,073 | 86,777 | 88,437 |
| Insertions and deletions on chromosome 20 | 18,595 | 20,406 | 20,221 | 20,683 |
| Transitions per transversion | 2.10 | 2.04 | 2.04 | 2.03 |
| Two different alleles per two equal ones | 1.65 | 1.60 | 1.80 | 1.68 |
| Structural variants, whole genome | 16,008 | 27,306 | 23,815 | 26,460 |

Mean depth 31.0, 99.4 % of the reads aligned; 1.01 copies of X and 1.00 of Y, as the sheet says XY. The other three had reads of 250 bases; HG002 with reads of 150 bases and the same depth
has 17,807 structural variants, so the lower number comes from the reads. The calls were not compared with those that the project itself published.

## 2026-12-25 — simulated tests at main, with eCLIP: passed

Commit `984c8ce`, on `test`, 8 cores each, the stages `first` and `inputs` of each.

| Pipeline | Job | Time |
|---|---|---|
| `ends` | 7032913 | 2 min 15 s |
| `rna` | 7032914 | 2 min 21 s |
| `chromatin` | 7032915 | 5 min 47 s |

## 2026-12-25 — the trio: the child's variants fit the parents

HG002, HG003 and HG004, each called alone by `dna`. Chromosomes 1 to 22, only where the trusted regions of all three people overlap; `bcftools` 1.25 with `+mendelian2`, one minute.
A person without a record at a place counts as having the reference there, so a missed variant shows up as an error too.

| Variants | Places | Do not fit | Share | Counter-check: father and child swapped |
|---|---|---|---|---|
| Single bases | 4,372,452 | 6,533 | 0.15 % | 23.0 % |
| All others, mostly insertions and deletions | 572,044 | 954 | 0.17 % | 25.7 % |

New mutations of the child are among those that do not fit, but they are few, usually under a hundred. The rest are errors in one of the three. Errors that happen to fit the parents are not
seen this way. X, Y and the regions outside the trusted ones were left out, and errors are more frequent there.

## 2026-12-25 — `dna` on HG003 and HG004: as good as HG002

Commit `7f8cd93`. HG004: job 7028237, 4 h 58 min on 32 cores, 114 GB of memory at most. HG003: job 7028234 with 32 cores was stopped by its limit of 3 hours, and job 7028235 went on with
14 cores for 4 h 1 min; the four finished parts of DeepVariant were kept. All steps ran for both.

Against the truth set 4.2.1 of Genome in a Bottle, chromosomes 1 to 22, `scripts/validate_variants.py` at `92ee9a6`, jobs 7030299 and 7030300, 16 min each:

| Person | Variants | In the truth | Missed | False | F1 |
|---|---|---|---|---|---|
| HG003, father | Single bases | 3,327,496 | 15,715 | 4,280 | 0.9970 |
| HG003, father | Insertions and deletions | 504,501 | 2,142 | 1,089 | 0.9968 |
| HG004, mother | Single bases | 3,346,610 | 15,686 | 3,366 | 0.9971 |
| HG004, mother | Insertions and deletions | 510,519 | 1,846 | 824 | 0.9974 |

HG002 had 0.9972 and 0.9976. Copies found: HG003 0.98 of X and 0.97 of Y; HG004 1.89 of X and 0.00 of Y, so the sex is right for both.
DeepVariant was trained on several of these genomes, so new people may do worse. Not checked: X and Y against a truth set, and
structural variants.

## 2026-12-25 — `chromatin` on ATAC-seq of GM12878 with all eight runs: 98 % of ENCODE's strict peaks

Commit `00cacee`, job 7028952, 44 min 32 s on 32 cores, 62 GB of memory at most. All steps ran, the coverage tracks too. R19 had used one of the four runs of each replicate.

| Measure | Replicate 1 | Replicate 2 |
|---|---|---|
| Fragments kept | 100.0 M | 85.0 M |
| Mitochondrial | 11.6 % | 10.5 % |
| Duplicates | 12.9 % | 11.2 % |
| Enrichment at gene starts | 11.7 | 11.4 |
| Peaks | 183,367 | 173,369 |
| Fragments in peaks | 50.7 % | 50.0 % |

151,244 peaks are common to both; over them the counts of the replicates correlate with r = 0.992 (log2).

Compared with ENCSR637XSC as in R19, in brackets the level of chance:

| Our peaks | Peaks of ENCODE | Ours that ENCODE has | ENCODE's that we have |
|---|---|---|---|
| Common to both replicates | ENCFF654BVB, conservative IDR | 68.3 % (7.2 %) | 98.1 % (10.1 %) |
| Common to both replicates | ENCFF748UZH, the default set | 96.0 % (10.0 %) | 83.5 % (8.9 %) |
| Replicate 1 | ENCFF764XLY, replicate 1 | 86.1 % (8.1 %) | 97.6 % (9.2 %) |
| Replicate 2 | ENCFF078VWH, replicate 2 | 89.5 % (8.1 %) | 96.6 % (9.0 %) |

So the peaks that R19 lacked were a matter of the number of reads. We now call more peaks than ENCODE's strict set, 151,052 against 101,911 after joining those that touch; most of the
others are in ENCODE's default set. ENCODE used a third replicate in the first two rows, and ours are part of its reads. The coverage tracks were written but not compared with anything.

## 2026-12-25 — simulated tests at main, with single reads and with `ends`: passed

On `test`, the stages `first` and `inputs` of each. The stage `compare` of `dna` was left out: it prints numbers and checks nothing.

| Pipeline | Commit | Job | Cores | Time |
|---|---|---|---|---|
| `dna` | `7ac136e` | 7031352 | 8 | 29 min 18 s |
| `chromatin` | `7ac136e` | 7031353 | 8 | 9 min 5 s |
| `methylation` | `7ac136e` | 7031354 | 8 | 1 min 56 s |
| `ends` | `9f7ded3` | 7031522 | 4 | 1 min 33 s |
| `rna` | `9f7ded3` | 7031523 | 4 | 3 min 37 s |

## 2026-12-25 — `methylation` on the EM-seq of a newborn: agrees with the authors' levels

Sample GSM8031499, reads SRR27696464, foreskin fibroblasts, passage 8. Commit `7f8cd93`, job 7028245, 1 h 19 min 45 s on 32 cores, 114 GB of memory at most. All 4 steps ran: alignment 65 min,
metrics 11 min, counting 12 min.

| Measure | Value |
|---|---|
| CpG methylation | 66.6 % |
| Conversion, from non-CpG sites and from mitochondria | 99.7 % each |
| Reads aligned | 99.9 % |
| Duplicates | 16.8 % |
| CpGs covered | 94.4 %, by 10 reads or more 91.3 % |
| Reads per CpG, mean | 27.2 |

No spike-in controls were found, as in the first sample.

**Compared with the levels that the authors published** for the same sample (GEO, `GSM8031499_NEO2_P8_meth.bw`, made with Bismark and DNMTools), autosomes, X and Y, CpGs with at least
10 reads in our run:

| Our run of | CpGs | Correlation | Mean level, ours and the authors' | Mean difference of a CpG, points | Differ by more than 30 points |
|---|---|---|---|---|---|
| this sample | 26,682,158 | 0.984 | 66.5 % and 65.8 % | 3.5 | 0.5 % |
| the other sample, GSM8031500, as a counter-check | 18,696,201 | 0.850 | 69.9 % and 64.2 % | 13.1 | 12.6 % |

The authors' file gives a level for each strand and no depth. The two strands were averaged without weights, and a strand without reads may stand there as 0; both lower the agreement.
Without the CpGs where only one strand is 0, the correlation is 0.987. The authors' levels are another pipeline's result, no truth.

`left_out.tsv.gz` lists 615,913 CpGs at variants, and the summary counts 619,278 variant positions. Likely reason, from the lead: the summary counts cytosines, the
list counts CpGs with both strands together. This was not checked for this sample.

## 2026-12-25 — all five simulated tests at main: passed

Commit `92ee9a6`, 8 cores each on `compute`. Every stage passed: `first` and `inputs` everywhere, and `depth` and `signal` of `nanopore` too. `signal` shows only the plan; no basecalling was run.

| Pipeline | Job | Time |
|---|---|---|
| `dna` | 7029894 | 19 min 47 s |
| `nanopore` | 7029895 | 25 min 27 s |
| `rna` | 7029896 | 3 min 16 s |
| `chromatin` | 7029897 | 6 min 17 s |
| `methylation` | 7029898 | 1 min 48 s |

## 2026-12-25 — R11: the reads of the cats are complete

Jobs 7025392 and 7029210: ERR14064517, DRR488561 and SRR31633376, 179 GB together. The archive or the proxy broke off several times, and each repeat went on where the last one stopped. With this
all downloads of R11 are done.

## 2026-12-25 — `rna` on SEQC again, for the coverage tracks: the tracks agree with the reads

Commit `00cacee`, job 7028951, 1 h 20 min on 16 cores, 23 GB of memory. The tables of genes and transcripts are identical, byte for byte, to those of the first run at `5218a9a`.

Checked on chromosome 21 of A and D, counting the aligned bases from the reads with other code than the pipeline's:

| Sample | Reads | Aligned bases in the reads | Sum of the track |
|---|---|---|---|
| A | with one place | 29,231,020 | 29,231,020 |
| A | with several places | 720,242,617 | 720,242,617 |
| D | with one place | 36,687,502 | 36,687,502 |
| D | with several places | 546,309,112 | 546,309,112 |

All values are whole numbers. The reads with several places are 15 to 25 times as many as the others on this chromosome; why was not looked at. The libraries of SEQC are not stranded, so the tracks per strand
have been tested on simulated reads only. The other chromosomes, and the samples B and C, were not checked.

The step `coverage` took 9 to 12 minutes for each sample. It reserves 8 threads and works mostly with one process for each track, so that the samples ran one after the other.

## 2026-12-25 — simulated tests of `rna` and `chromatin` with the coverage tracks: passed

Commit `00cacee`, 8 cores each on `compute`, the stages `first` and `inputs`. `rna`: job 7028949, 3 min 47 s. `chromatin`: job 7028950, 4 min 15 s. All checks passed in both.

## 2026-12-25 — `nanopore` on chromosome 20 of HG002: finished, the tandem repeats took an hour

Commit `6f984ab`, job 7027343, 2 h 26 min on 28 cores, at most 55 GB of memory. All steps are done. The small variants are in the entries below: too many reads for DeepVariant.

The step `repeats` (STRdust, 16 threads) took 64 minutes, from 11:33 to 12:37, although the reads are of one chromosome. It goes over the 381,934 repeats of the whole genome. Of the 8,860 repeats of chromosome
20, 8,831 have a genotype; the first and the second haplotype carry the changed length alone about equally often (1,045 and 1,183). Elsewhere 4,975 repeats have a genotype, from reads that align outside of
chromosome 20. How long the step takes with reads of the whole genome was not measured.

Not checked against a truth: the lengths of the repeats, the structural variants, and the methylation.

## 2026-12-25 — `nanopore`, chromosome 20 at half depth: the single bases are found

Job 7028711, 14 min 4 s, 20 cores: a random half of the reads of the pipeline's own alignment, about 48x, called with the same DeepVariant and compared with the truth set.

| Variants, chromosome 20 | Reads | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|
| Single bases | all | 71,333 | 2,138 | 67 | 0.9700 | 0.9990 | 0.9843 |
| Single bases | half | 71,333 | 29 | 49 | 0.9996 | 0.9993 | 0.9995 |
| Insertions and deletions | all | 11,256 | 1,176 | 506 | 0.8955 | 0.9535 | 0.9236 |
| Insertions and deletions | half | 11,256 | 1,003 | 648 | 0.9109 | 0.9421 | 0.9262 |

So with fewer reads the insertions and deletions gain in recall and lose in precision, and the F1 hardly changes. One random half was tested. These calls come straight from DeepVariant, without the phasing and
the later steps of the pipeline. Chromosome 20 was kept out of the training of DeepVariant.

## 2026-12-25 — Why `nanopore` misses true variants: the depth

Jobs 7028553 and 7028661 called 2 Mb of chromosome 20 of HG002 (12 to 14 Mb) with DeepVariant 1.10.0, model ONT_R104, at several depths. Counted are the 2,414 true single-base variants with one alternative
base inside the trusted regions.

| Reads | Depth | Called | Without a call | Called as reference |
|---|---|---|---|---|
| Random half | 47 | 2,413 | 1 | 0 |
| One flow cell | 48 | 2,413 | 1 | 0 |
| Random 60 % | 57 | 2,413 | 1 | 0 |
| Random 70 % | 66 | 2,410 | 4 | 0 |
| Random 80 % | 75 | 2,394 | 20 | 0 |
| Random 90 % | 85 | 2,353 | 51 | 10 |
| All | 94 | 2,274 | 126 | 14 |
| All, without the small model | 94 | 2,191 | 210 | 13 |

The loss begins at about 65x and grows with the depth. The small model of DeepVariant is not the cause: without it more is lost. The run on all reads gave the same numbers here as the pipeline did. Tested
on one sample and one region. No test of insertions and deletions, of HiFi reads, or of short reads at a high depth. The first job ended with an error in its last step, the counting, which was then done by
hand.

The short reads of HG002 (45x) do not show this: 110 of the 71,333 true single-base variants of chromosome 20 have no call, and there only 28 % of the reads (median) carry the variant.

## 2026-12-25 — `nanopore` on chromosome 20 of HG002: small variants miss 3 % of the single bases, cause open

Commit `6f984ab`, job 7027343, 28 cores; all steps but the tandem repeats are done. Two flow cells together, 96.7x. Compared with the truth set by job 7028525, 3 min 23 s:

| Variants, chromosome 20 | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|
| Single bases | 71,333 | 2,138 | 67 | 0.9700 | 0.9990 | 0.9843 |
| Insertions and deletions | 11,256 | 1,176 | 506 | 0.8955 | 0.9535 | 0.9236 |

Oxford Nanopore published for one of the two flow cells, over the whole genome and with the caller Clair3: recall 0.9982 for single bases, 0.9003 for insertions and deletions. So the
single bases are too low here. 2,041 of the 2,138 missed ones are in the output of DeepVariant with the filter `NoCall` and the genotype `./.`, at a median depth of 100 and with 46 % of the
reads carrying the variant. They lie all over the chromosome, and the kinds of base changes are as in the variants that were found. The false calls are few.

The quality of the genotype (`GQ`) at these 2,041 sites is 2 to 19, with a median of 5; 80 % are below 10. None of the 56,285 `NoCall` sites of the chromosome has 20 or more. So DeepVariant is
unsure at these sites, although half of the reads carry the variant.

Job 7028553 tests it on 2 Mb: both flow cells, one of them, both at half depth, and both without the small model of DeepVariant.

## 2026-12-25 — R13: `dna` on HG002 against the truth set, passed

Genome in a Bottle 4.2.1, inside its trusted regions. Job 7027692, 14 min 38 s, 37 GB of memory; job 7027693, 4 min 35 s. Calls of job 7026296, comparison at `9e6da17`.

| Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|
| Single bases, chromosomes 1 to 22 | 3,365,127 | 16,323 | 2,320 | 0.9951 | 0.9993 | 0.9972 |
| Insertions and deletions, chromosomes 1 to 22 | 525,469 | 1,961 | 617 | 0.9963 | 0.9989 | 0.9976 |
| Single bases, chromosome 20 | 71,333 | 293 | 15 | 0.9959 | 0.9998 | 0.9978 |
| Insertions and deletions, chromosome 20 | 11,256 | 33 | 13 | 0.9971 | 0.9989 | 0.9980 |

Chromosome 20 was kept out of the training of DeepVariant. It is no worse than the rest, so there is no sign that the result comes from the training. The calls that Google published have an F1 of
0.9961 and 0.9946 over chromosomes 1 to 22, from about 30x; ours come from a mean depth of 44.7 and longer reads, so this does not show that our pipeline is better.

X and Y counted again at `7f8cd93`, job 7028241, 2 min 16 s: 0.982 copies of X, 0.958 of Y (2.196 before), 1,013 mitochondria per cell. The run folder keeps its old numbers.

## 2026-12-25 — Submitted: the parents, X and Y again, EM-seq of the newborn, the first UK genome

All at `7f8cd93`, in the order of the lead. A `dna` run has up to three jobs of 3 hours; a later one starts only if the one before it fails or reaches its limit.

- HG003: jobs 7028234 to 7028236. HG004: jobs 7028237 to 7028239. A run folder and a checkout for each.
- X and Y of HG002 with the new scripts: job 7028241, written beside the run, which stays as it was.
- `methylation` on SRR27696464, sample GSM8031499: job 7028240 downloads, then job 7028245 runs.
- The first of the eleven people of the Personal Genome Project UK with recorded traits, uk35C650, ERR1726424: jobs 7028242 to 7028244. All 22 files have their mark of a checked checksum.

## 2026-12-25 — R13 finished: `dna` on HG002, not yet compared with the truth set

Job 7026296, 32 min 10 s: the last two parts of DeepVariant, the final VCF and the report. All 9 steps are done, 16 output files were verified. The small variants ran at `9e6da17`, the
steps before them at `65e3de4`.

| Measure | Value |
|---|---|
| Depth, mean and median | 44.7 and 46 |
| Bases with a depth of 20 or more | 95.1 % |
| Duplicates | 11.1 % |
| SNVs that passed, one kind only at the site | 3,977,819 |
| Insertions and deletions that passed, one kind only at the site | 931,546 |
| Structural variants that passed: insertions, deletions, translocations | 14,724, 12,118, 233 |

| Step | Time on 40 cores |
|---|---|
| Alignment | 47 min |
| Structural variants | 38 min |
| Small variants, nine parts in two jobs | about 3 h 30 min |
| Metrics | 11 min |

DeepVariant took 35 GB of memory at most as Slurm sampled it, alignment 98 GB by the record of oxo-flow. Between positions 20 and 50 million of X, where this male sample has one copy,
the final file has only genotypes with one allele. The comparisons, jobs 7027692 and 7027693, wait for a place in `test`; 7026297 and 7025446 were not needed and are cancelled.

## 2026-12-25 — R13: DeepVariant goes on over the time limit

Job 7026295 was stopped by its limit of 3 hours at 10:28, with seven of nine parts done, 22 to 30 min each. Job 7026296 began at 10:29 on the same node, skipped the seven and went on
with the eighth. So a real genome continues after a limit, not only the simulated one. The two comparisons with the truth set, whole and for chromosome 20, wait for its success;
7026297 and 7025446 now start only if the job before them fails.

The other six runs of ATAC-seq came with job 7027317 in 17 min 56 s, checksums right.

## 2026-12-25 — R11, the dogs are complete; the data of the `nanopore` run are ready

- Dogs: job 7025391, 2 h 35 min 20 s, five genomes, 177 GB, checksums right. The cats follow as job 7025392.
- Chromosome 20 of HG002, nanopore: job 7027321, 7 min 56 s, 365,852 aligned reads in two files, 7.4 GB. Both files are whole by `samtools quickcheck`.
- The index `repeats` in `references/human`: job 7027342, 1 min 33 s, 381,934 repeats. `ref.fa`, its index and `nuclear.bed` kept their size and date.

## 2026-12-25 — Submitted: ATAC-seq with all eight runs, and `nanopore` on chromosome 20 of HG002

Both at `6f984ab`, asked for by the lead, with a lower priority than HG002.

- ATAC-seq: job 7027317 downloads the other six runs, then job 7027318 runs `chromatin` with four runs for each replicate.
- `nanopore`: job 7027321 cuts chromosome 20 out of two public BAM files, `calls.sorted.bam` of the flow cells PAW70337 and PAW71238 in
  `ont-open-data/giab_2025.01/basecalling/sup/HG002` (R10.4.1, model sup 5.0.0, 5mC and 5hmC; 172 and 157 GB as a whole). A cut-out part cannot be checked against the published
  checksum of the whole file; `samtools quickcheck` looks for its end. Job 7027342 builds the missing index `repeats` in `references/human`: a dry run showed only this step. Then
  job 7027343 runs the pipeline.

## 2026-12-25 — R19 finished: `chromatin` on ATAC-seq of GM12878 agrees with the peaks of ENCODE

Commit `9e6da17`, job 7026393, 12 min 45 s, 36 GB of memory at most as Slurm sampled it, 36 cores. All 11 steps ran.

| Measure | Replicate 1 | Replicate 2 |
|---|---|---|
| Fragments kept | 26.2 M | 22.6 M |
| Mitochondrial | 11.6 % | 10.7 % |
| Duplicates | 7.7 % | 5.9 % |
| Enrichment at gene starts | 12.6 | 12.1 |
| Peaks | 126,040 | 115,564 |
| Fragments in peaks | 46.6 % | 45.7 % |
| Reads, line `decoy` (the virus EBV) | 97,228 of 68,606,182 | 92,312 of 57,281,892 |

98,512 peaks are common to both. The table of counts names no decoy. Over these peaks the counts of the replicates correlate with r = 0.981 (log2).

Compared with the peaks that ENCODE published for ENCSR637XSC, on chromosomes 1 to 22 and X, any overlap counts. In brackets the same after moving the first set by 100 kb, the
level of chance.

| Our peaks | Peaks of ENCODE | Ours that ENCODE has | ENCODE's that we have |
|---|---|---|---|
| Common to both replicates | ENCFF654BVB, conservative IDR | 92.3 % (7.3 %) | 83.9 % (6.9 %) |
| Common to both replicates | ENCFF748UZH, the default set | 99.2 % (10.0 %) | 54.5 % (5.9 %) |
| Replicate 1 | ENCFF764XLY, replicate 1 | 96.9 % (7.9 %) | 71.6 % (6.3 %) |
| Replicate 2 | ENCFF078VWH, replicate 2 | 98.1 % (8.0 %) | 67.5 % (5.9 %) |

ENCODE had more reads: four runs for each replicate, of which we used one, and in the first two rows a third replicate as well. That can explain peaks that we do not have, but it was
not tested with all runs. The comparison is not independent of the reads: ours are part of theirs.

## 2026-12-25 — R18 finished: `rna` on SEQC, the known mixtures are found again

Commit `5218a9a`, job 7026293, 39 min 6 s, 49 GB of memory at most as Slurm sampled it, 20 cores, 100 GB asked. All 15 steps ran. Alignment took 2.5 to 6.5 min for each sample.

| Sample | Fragments | Unique | Assigned | Duplicates | Ribosomal | Mitochondrial | Exonic | Genes found |
|---|---|---|---|---|---|---|---|---|
| A | 16.0 M | 87.6 % | 85.5 % | 18.9 % | 0.8 % | 5.9 % | 90.3 % | 18,934 |
| B | 26.1 M | 91.3 % | 86.5 % | 21.4 % | 2.5 % | 11.3 % | 89.7 % | 20,742 |
| C | 30.6 M | 90.6 % | 87.5 % | 22.6 % | 1.2 % | 7.4 % | 90.4 % | 22,356 |
| D | 22.7 M | 91.0 % | 86.9 % | 19.4 % | 2.0 % | 9.9 % | 90.0 % | 21,290 |

All four libraries were found to be unstranded.

The check: C is mixed from 3 parts A and 1 part B, D from 1 part A and 3 parts B. Each was fitted as a sum of A and B, over the 13,027 protein-coding genes with a TPM of 5 or
more in A or B, without the mitochondria.

| Measure | C | D | Control: the mix of the other sample |
|---|---|---|---|
| Genes within a factor of 1.25 of the fitted mix | 93.9 % | 94.1 % | 34 % |
| Median difference, log2 | 0.080 | 0.074 | 0.50 |

The odds of A to B in C are 9.17 times those in D; the plan of the mix gives 9. Of the 3,708 genes that differ more than fourfold between A and B, 96.6 % lie in the right order over
all four samples. The amounts were fitted from the same data, as A and B hold different shares of mRNA, so this tests that the values are proportional, not that each gene is
right in absolute terms. Not compared with other pipelines or qPCR. One library of each sample, so no replicates.

## 2026-12-25 — R19 submitted: `chromatin` on ATAC-seq of GM12878

The reads came with job 7025826 in 5 min 41 s, 6 GB, checksums right. The run is job 7026393 at `9e6da17`, 36 cores, 130 GB, 3 hours in `test`, after the `rna` run. Both replicates are
one group. The dry run shows all 11 steps.

## 2026-12-25 — R18: the index for `rna` is ready

Job 7026108, 43 min 27 s on 16 cores, 21.8 GB of memory at most as Slurm sampled it. The index step took 36 min; the index has 26 GB on disk. The run on SEQC, job 7026293 at
`5218a9a`, began at 07:37 with 20 cores and 100 GB.

## 2026-12-25 — R13 goes on: DeepVariant in parts

Job 7026106 was stopped after 27 min 16 s in the first stage of DeepVariant; nothing of that step was kept. Job 7026295 (`test`, 40 cores, 150 GB, 3 hours) continues
the same run folder with `small_variants.sh` of `9e6da17`, which calls the genome in up to about ten parts and goes on after the last finished one. All other steps ran at
`65e3de4`, and their scripts and rules in the folder are unchanged. So `y_copies` of this sample is still the old count, 2.196; the sex, XY, is right.

A dry run on a copy showed the six finished steps skipped, and only `small_variants`, `final_vcf` and `report` to run. After it wait 7026296 and 7026297 in `test`, then
7025446 on `compute`, each after the end of the one before. The mitochondrial calls were finished by 7026106.

## 2026-12-25 — R18: the reads of SEQC are complete

Job 7025825, 21 min 30 s: 17 runs, 15 GB, all checksums right. The run `rna` is job 7026293 and waits for the index, 7026108.

## 2026-12-25 — R11, the trio is complete

Job 7025390, 59 min 4 s: HG003 and HG004 are there with the right checksums, 100.5 GB for all three. The sheet is `data/trio/samples.tsv`; the sex is still to be filled in. SEQC follows
as job 7025825.

## 2026-12-25 — R18: the index for `rna` stopped, as it began to build the human reference again

Job 7025824, `just-pipelines reference human rna chromatin` at `65e3de4`, was cancelled after 3 minutes. oxo-flow said "rule definition changed: bwa_mem3, describe, fetch" and began
again with the download, in the folder that HG002 was reading. The cause, found later by the lead in a small test: oxo-flow repeats a step when the path of its image changes, and the two jobs ran from two checkouts. No file of the reference was replaced:
sizes and times are the old ones. But the record of oxo-flow in `references/human` no longer lists `fetch`, `describe` and `bwa_mem3` as finished, so the next `reference human ...`
there starts from the download again.

The index is now built in a folder of its own, `.cache/runs/references-rna`, job 7026108.

## 2026-12-25 — R15 finished: `methylation` on a human EM-seq sample

Commit `65e3de4`, job 7025822, 40 min 53 s, 101.1 GB of memory at most, 36 cores. All 4 steps ran: alignment 32 min, counting 5 min, metrics 7.5 min. The lead compared the
counts with those of entropy-age: they agree well, see [VALIDATION.md](VALIDATION.md).

| Measure | Value |
|---|---|
| CpG methylation | 67.4 % |
| Conversion, from non-CpG sites | 99.4 % |
| Conversion, mitochondria | 99.3 % |
| Reads aligned | 99.9 % |
| Duplicates | 14.4 % |
| CpGs covered | 94.1 %, by 10 reads or more 64.0 % |
| Reads per CpG, mean | 13.7 |
| CpGs reported on the decoy | 0 |

No spike-in controls were found in the sample, so the conversion rests on non-CpG sites and mitochondria.

## 2026-12-25 — R13, under way: HG002 aligned, the count of Y is wrong

Job 7025445. The alignment took 46 min 53 s on 40 cores and at most 105.6 GB; mean coverage 44.7. DeepVariant starts only when the structural variants are finished, and cannot go on in
the middle, so job 7026106 gives it 3 hours of its own in `test`; 7025446 on `compute` comes after that.
The structural variants took 37 min 38 s on 8 cores. Then 7025445 was cancelled on purpose, and 7026106 began at 06:59 CET, keeping the five finished steps.
**DeepVariant will not fit into 3 hours.** Measured after 7 minutes: each of the 40 processes of its first stage, `make_examples`, finds 2,000 candidates in about 100 s. If HG002 has
as many as Google's published calls have records, 7.9 million, that stage alone needs about 2 h 45 min; two more follow. The job runs on for the measurement and is expected to be
stopped by the limit at 09:59 CET.

`qc/*.copies.json` says 2.196 copies of Y, expected 1. Cause: the count takes all reads. Of the reads of Y (without duplicates), 2.13 million lie in the single megabase
56, a repeat, where most megabases have about 100,000. X is right, 0.972, and so is the sex, which is taken from X.

## 2026-12-25 — R15, submitted: `methylation` on a human EM-seq sample

Commit `65e3de4`, SRR27696463 (GSM8031500), 66.6 Gb, `library` = `emseq`, human reference from Ensembl 116, `tmp = "/scratch"`. Job 7025822 in `test`, 36 cores, 150 GB, limit
3 hours, beside HG002 on the other node. If the limit stops it, the same command continues it. The 29.0 GB of reads came in 37 minutes, 13 MB/s, with the right checksums (job 7025389).

## 2026-12-25 — R18 and R19, references and downloads submitted

All in `test`:

- `just-pipelines reference human rna chromatin`: 7025824, commit `65e3de4`, 16 cores, 64 GB, after R15. `chromatin` uses the bwa-mem3 index that is there already.
- Reads, with the `fetch` of `decf891`, after HG003 and HG004 and before the dogs and cats: SEQC 7025825 (17 runs), then ATAC-seq of GM12878 7025826 (2 runs).

## 2026-12-25 — R13, submitted: `dna` on HG002

Commit `decf891`, SRR11321732, 179.9 Gb, sex XY, human reference from Ensembl 116, `tmp = "/scratch"`. Two jobs on the same run folder, one after the other:

1. 7025445: partition `test`, 40 cores, 150 GB, limit 3 hours. The group of `itmz` was at its limit of 320 cores, so nothing could start there, while a node of `test` was idle.
2. 7025446: `compute`, account `itmz`, 16 cores, 120 GB, limit 3 days, `--nice=100`. It starts when the first has ended and goes on after the last finished step.

The reads of HG002 were complete at 05:27 CET: with the new `fetch` the last 13.7 GB took under 10 minutes, and the checksums are right.

## 2026-12-25 — R8 cancelled, nothing tested

The launcher 7024581 waited in vain for 2 hours 25 minutes: `requeue` had not started its first step, 7024582. Both were cancelled, as the lead asked for this case.
So `--profile haumea-requeue` and the restart of a step that was requeued are still untested.

## 2026-12-25 — R11 and R15, all downloads go on with the new `fetch`

Job 7025060 was cancelled after 53 minutes: the first file of HG002 had not grown since 04:47, as the old version had left it again. 25.9 of 39.6 GB were there and are kept.
The downloads now use commit `decf891`, which fetches in segments over several connections. All are in `test` with a limit of 3 hours, one after the other, so that they
do not share the line:

| Order | Job | What |
|---|---|---|
| 1 | 7025388 | HG002, since 05:17 CET; measured over 45 s: 23 MB/s |
| 2 | 7025389 | EM-seq reads for R15, 29.0 GB |
| 3 | 7025390 | HG003 and HG004, then the sheet of the trio |
| 4 | 7025391 | dogs, 197.5 GB; instead of 7024662, which never began in `requeue` |
| 5 | 7025392 | cats, 198.0 GB; instead of 7024663, which never began in `requeue` |

A job starts when the one before has ended in any way. One that the limit stops is submitted again and continues.

## 2026-12-25 — R12 finished with the cat; the methylation index of R15 is ready

Both at commit `71f21d7`, 16 cores, in `test`:

- Cat reference for `dna`: job 7025146, 10 min 11 s in all, 45.8 GB of memory at most. The index of bwa-mem3 took 5 minutes. All 15 files are there.
- Human methylation index: job 7024957, 17 min 58 s, 112.0 GB of memory at most, with 170 GB allowed. `meth/cpgs.tsv` has the 195 sequences and 29.3 million CpGs. The step
  asks for 160 GB and 6 hours.

## 2026-12-25 — R12: the dog reference is ready, the cat moved to `test`

- Dog: commit `71f21d7`, job 7025008, 9 min 27 s in all, 43.9 GB of memory at most, 16 cores. The index of bwa-mem3 took 4 min 22 s. All 15 files are there.
- Cat: 7024666 was cancelled in `requeue` before it began. The same build at `71f21d7` is job 7025146 in `test`, with 64 GB, as for the dog.

## 2026-12-25 — R11, the trio started again: the download had given up on files

Job 7024760, commit `735a4f5`, was cancelled after 51 minutes with 30 of 100.5 GB. Four of the six files had stopped growing between 03:51 and 04:11, both files of HG002
among them. The likely cause, from the code: `download` in `src/just_pipelines/ena.py` leaves a file after 5 lost connections, takes the next one, and reports it only when all
others are done. The count of tries does not start again when a try has brought data. Measured with curl: EBI sent 10 MB/s over one connection and closed a second
one, opened at the same time, without an answer.

It runs again as job 7025060, and 7025061 if the limit of 3 hours stops it: one sample after the other, HG002 first, two files at a time, and the command is repeated until the
sample is complete. What was there is kept.

## 2026-12-25 — R16 passed: no results on the decoy

Commit `0cd5008` of the branch `loop`, 16 cores each, `first` and `inputs`:

| Test | Job | Time | Result |
|---|---|---|---|
| `dna` | 7024998 | 11 min 57 s | passed, all 176 small variants in every sample |
| `nanopore` | 7024999 | 13 min 6 s | passed, 0 problems |
| `rna` | 7025000 | 3 min 39 s | passed |
| `methylation` | 7025001 | 2 min 0 s | passed |
| `chromatin` | 7025002 | 3 min 38 s | passed |
| `methylation`, script of `main` | 7025003 | 1 min 4 s | failed with "has results on the decoy", as it must |
| `chromatin`, script of `main` | 7025004 | 2 min 27 s | failed with "has results on the decoy", as it must |

The other complaints of the two counter-checks fit the same cause: about 800 calls outside the CpGs of the reference in three samples of `methylation`; in `chromatin`
peaks and counts on the virus, and one FRiP of 0.275 instead of 0.255.

## 2026-12-25 — R12: the human reference is ready, the dog moved to `test`

- Human, from Ensembl 116: commit `71f21d7`, job 7024907, 13 min 48 s in all, 56.1 GB of memory at most, 16 cores. The index of bwa-mem3 took 7 minutes of that; the step
  allows 120 GB. Both checks of the sequence had passed.
- Dog: 7024665 was cancelled in `requeue` before it began. The same build at `71f21d7` is job 7025008 in `test`, with 64 GB, after R16, at the lead's request.
- The methylation index 7024957 now waits for R16 as well: no node had its 170 GB free, and it held back the jobs of R16.

## 2026-12-25 — R16, submitted: no results on the decoy

Commit `0cd5008` of the branch `loop`, partition `test`, 16 cores each, a new checkout and a new work folder for every job. The simulated genome now has a decoy with
reads, and no result may name it.

- `first` and `inputs`: `dna` 7024998, `nanopore` 7024999, `rna` 7025000, `methylation` 7025001, `chromatin` 7025002.
- Counter-check, `first` only, with one script of `main` at `6123cda` put into the checkout: `methylation` 7025003 (`methylation_calls.sh`), `chromatin` 7025004
  (`fragments.sh`). These two must fail with "has results on the decoy".

## 2026-12-25 — `dna` passed again on simulated data, before R13

Commit `71f21d7`, job 7024908, 9 min 38 s, 11.8 GB of memory at most, 16 cores. All 176 small variants and no problem, in `first` and in the four samples of `inputs`,
with the changed step for structural variants.

## 2026-12-25 — R15, download and index submitted

Both in `test`, each with its limit of 3 hours, both waiting for an earlier job:

- The reads of SRR27696463 (29.0 GB), commit `735a4f5`, job 7024956, after the trio, so that the two do not share the line.
- `just-pipelines reference human methylation`, commit `71f21d7`, job 7024957, 16 cores and 170 GB, after the human reference 7024907 has succeeded. The step
  asks for 160 GB and up to 6 hours; its true time is not known yet. If the limit stops it, `meth/` in the reference is removed and it goes to `requeue`.

## 2026-12-25 — `dna` on simulated data once more, submitted

Commit `71f21d7`, job 7024908, partition `test`, 16 cores, a new checkout and a new work folder: `first` and `inputs`. The lead asked for it before R13, as the step for
structural variants changed.

## 2026-12-25 — R12, the human reference stopped and started again

Job 7024879 was stopped while it downloaded, at the lead's request: a reference built at `e0bdf19` is refused by later commits. The same build runs again from
the start at `71f21d7`, job 7024907, in `test`, with the same limit and the same checks afterwards.
Download and preparation took 6 minutes. Both checks passed: `contigs.tsv` has 195 lines, and 23.6 of the 57.2 million bases of Y are known. The index is being built.

## 2026-12-25 — R14 passed: `nanopore`, all three stages

Commit `ce73db0`, job 7024814, 10 min 28 s, 11.8 GB of memory at most, 16 cores. `first` and `inputs` ended with no problem, the positions, lengths and genotypes of the
tandem repeats included; `signal` passed.

## 2026-12-25 — R12, the human reference submitted again, from Ensembl 116

Commit `e0bdf19`, job 7024879, a new checkout, 16 cores and 120 GB, now in `test` with its limit of 3 hours, as a node there was idle. The old build had everything but
the index after 5 minutes; how long the index takes is not known. If the limit stops it, the folder is moved away and it goes to `requeue`. To check afterwards:
`contigs.tsv` has 195 lines, and Y has far fewer known bases than its length.

## 2026-12-25 — R14, submitted: `nanopore` with the repeats at the right base

Commit `ce73db0`, job 7024814, partition `test`, 16 cores, a new checkout and a new work folder with its own reference: `first`, `inputs`, `signal`.

## 2026-12-25 — R12, the human reference cancelled

Job 7024664 was cancelled before it began, at the lead's request: the profile changes to the sequence of Ensembl. The dog 7024665 and the cat 7024666 stay in the queue.

## 2026-12-25 — R11, the trio moved to the partition `test`

Commit `735a4f5`. Nothing of ours had started in `requeue`, while `test` was idle and R13 needs the trio. So 7024661 was cancelled before it began, and the same
command runs in `test` as job 7024760 since 03:31 CET, with the limit of 3 hours. Job 7024761 continues the download if that one is stopped by the limit, and is
dropped otherwise. The rate in the first minute, over 20 s: 8 MB/s; at that rate the 100.5 GB need about 3.5 hours. The dogs and the cats stay in `requeue`.

## 2026-12-25 — R9, `nanopore`, the stages `signal` and `inputs`: no further faults

Commit `735a4f5`, job 7024707, 3 min 54 s, 9.9 GB of memory at most, 16 cores. `signal` passed. `inputs` failed in 15 checks, five for each of its three samples
(`finished`, `unproven`, `hifi`), all of them the positions of the tandem repeats, as in `first`. Every other check is right. All three stages run again after the fix.

## 2026-12-25 — R10 passed: `dna` again

Commit `735a4f5`, job 7024658, 8 min 52 s, 11.4 GB of memory at most, 16 cores. All 176 small variants and no problem, in `first` and in the four samples of `inputs`.
The MultiQC report of `inputs` has the rows `ready` and `unmarked`, and every VCF, `ready.sv.vcf.gz` included, holds the name of its sample.

## 2026-12-25 — R9, `chromatin` passed

Commit `75a0892`, job 7024706, 2 min 44 s, 1.0 GB of memory at most, 16 cores. `first` and `inputs` passed with the corrected test data; reused alignments
gave the same fragments.

## 2026-12-25 — R9, `nanopore` failed in the check of `first`: repeats one base off

Commit `735a4f5`, job 7024655, 5 min 58 s, 11.6 GB of memory at most, 16 cores. All 23 steps ran. Small variants, phasing, structural variants, methylation and
mitochondrial variants are right. Ten checks failed, five for each sample, all for one reason: the four tandem repeats have the right lengths and
genotypes, but begin one base too early.

The cause is `$2 - 1` in `modules/reference/repeats.oxoflow`: with `-f bed`, pytrf 1.5.0 already counts from zero. Tested by hand on the files of this run:
without the `- 1`, STRdust gives all four at the expected place in both samples. The stages `signal` and `inputs` follow as job 7024707, to find further faults.

## 2026-12-25 — R9, `chromatin`, stage `inputs`: no further faults

Commit `735a4f5`, job 7024669, 1 min 10 s. It failed only in the same four checks of single reads as `first`. The test ended there, so its last comparison was made
by hand: the fragments of `atac_1`, `input` and `single_input` from reused alignments are the same as those of `first`.

## 2026-12-25 — R9, `chromatin` failed in the check of `first`

Commit `735a4f5`, job 7024657, 1 min 40 s, 1.0 GB of memory at most. All 39 steps ran; the peaks, the counts and the paired samples are right. Single reads
have too few duplicates: 0.076 (`single`) and 0.067 (`single_input`), expected 0.125; the NRF differs in the same way.

The cause is in the test data: `read_pair` in `make_data.py` turns each pair around at random, copies too, so half of the copies of a single read
show the other end of the molecule. Measured in `single`: all 3832 reads that start like an earlier one are marked. The stage `inputs` runs on the same files
as job 7024669, to find further faults.

## 2026-12-25 — R9, `methylation` passed

Commit `735a4f5`, job 7024656, 1 min 24 s, 1.4 GB of memory at most, 16 cores. `first` and `inputs` ended with "All as expected."

## 2026-12-25 — R9 to R12, submitted

Commit `735a4f5`, a clean checkout for each run, all three downloads from one. Account `cluster`.

- R9, partition `test`: `nanopore` 7024655, `methylation` 7024656, `chromatin` 7024657, all stages from the start.
- R10, partition `test`: `dna` 7024658, `first` again and then `inputs`.
- R11, partition `requeue`: `just-pipelines fetch` of the trio 7024661 (100.5 GB), the dogs 7024662 (197.5 GB) and the cats 7024663 (198.0 GB). A job
  that is stopped starts again and continues. Four files at once came with 9 MB/s together in a test of 20 s; at that rate all three
  need about 15 hours, if they share it. Limit: 2 days.
- R12, partition `requeue`: `just-pipelines reference GENOME dna` for human 7024664, dog 7024665 and cat 7024666, each on one node with 16 cores and
  120 GB, as the step for the index asks. Limit: 14 hours, the sum of the steps' own limits. These are not requeued by themselves, as a step
  that is stopped could leave half a file. The old human reference was moved to `references/human.old-2026-12-25`.

## 2026-12-25 — R8, running

Commit `9c01ee3`, launcher job 7024581: R1 with `--profile haumea-requeue`. The launcher has 2 cores on `itmz`, partition `compute`, so that
nothing stops it; the steps are jobs in `requeue`.

## 2026-12-25 — R7 failed: `chromatin`, step `fragments`

Commit `9c01ee3`, job 7024546, 22 s, stage `first`. samtools 1.25 refuses the hexadecimal number in `required_fields=0x1ff`
(`pipelines/chromatin/scripts/fragments.sh`): "Unrecognised suffix 'x1ff'". Measured: with 511, the same number, columns 1 to 9 of a test file
are the same as without the option. `inputs` did not run.

## 2026-12-25 — R6 failed: `methylation`, the check of `first`

Commit `9c01ee3`, job 7024559, 44 s, 1.3 GB of memory at most. All steps ran. The levels at CpGs are right in all samples; five checks failed:

| Sample | Check | Found | Expected |
|---|---|---|---|
| `wgbs` | conversion, lambda | 98.60 | 99.35 to 99.65 |
| `wgbs` | conversion, mitochondria | 98.43 | 99.35 to 99.65 |
| `single` | conversion, lambda | 98.52 | 99.35 to 99.65 |
| `single` | conversion, mitochondria | 98.33 | 99.35 to 99.65 |
| `single` | duplicates | 11.83 | 4 to 8 |

Likely causes, not proven: 1 % of the simulated molecules escape the conversion, and 99.5 % of the other 99 % is 98.5 %, so the rates seem to
count these molecules. Single reads that start at the same base by chance count as duplicates. `inputs` did not run.

## 2026-12-25 — R5 failed: `nanopore`, step `phase`

Commit `9c01ee3`, job 7024532, 5 min 44 s, 11.3 GB of memory at most, stage `first`. Exit code 141, a broken pipe, and nothing in the log of the step.
In `pipelines/nanopore/scripts/long_phase.sh`, `gzip | sed '/^#CHROM/q'` ends `sed` before `gzip` has written everything. Repeated by hand:
`gzip` ended with 141 in 10 of 10 tries, and with 0 in 10 of 10 without the `q`. `inputs` and `signal` did not run.

## 2026-12-25 — R3 passed: image `methylation`

Commit `9c01ee3`, job 7024530, 4 min 48 s, 10.4 GB of memory at most, 16 cores. The image has 135 MB. The last step of the build started all its programs.

## 2026-12-25 — R1 passed: `dna` on simulated data

Commit `9c01ee3`, job 7024528, 8 min 42 s, 11.5 GB of memory at most, 16 cores. All 176 small variants found and no problem, in `first` and in the four
samples of `inputs`. The MultiQC report of `first` lists the trimming of both lanes.

Two faults that the check does not see, in samples whose alignment is reused: the names inside come from the old read groups. So the MultiQC report
of `inputs` shows one row `twolanes` in place of `ready` and `unmarked`, and the sample in `ready.sv.vcf.gz` is called `twolanes`.

## 2026-12-25 — R4 passed: image `chromatin`

Commit `9c01ee3`, job 7024531, 3 min 16 s, 7.1 GB of memory at most, 16 cores. The image has 379 MB. The last step of the build started macs3 3.1.0,
bigtools 0.5.8, polars 2.1.0 and polars-bio 0.38.0.

## 2026-12-25 — R2 passed: `rna` on simulated data

Commit `9c01ee3`, job 7024529, 2 min, 1.3 GB of memory at most, 16 cores. `first` and `inputs` both ended with "All checks passed".
This was the first run with the image and the launcher.

## 2026-12-25 — R1 to R5, submitted

Commit `9c01ee3`, one clean checkout for each test and one for both image builds. Account `cluster`, partition `test`, 16 cores.
40 GB of memory for a test, 48 GB for an image.

- R1, job 7024528: `pipelines/dna/test/run.sh WORK first`, then `inputs`
- R2, job 7024529: `pipelines/rna/test/run.sh WORK first`, then `inputs`
- R3, job 7024530: `scripts/build-image.sbatch methylation`
- R4, job 7024531: `scripts/build-image.sbatch chromatin`
- R5, job 7024532: `pipelines/nanopore/test/run.sh WORK first`, then `inputs`, then `signal`

The tests use the images `tools`, `rna` and `nanopore` that were there already. Temporary files are in the run folder, not on `/scratch`,
because the test scripts have no option for it.
