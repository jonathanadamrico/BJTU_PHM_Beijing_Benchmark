## Reproducible Benchmarking with BJTU-RAO and PHM Beijing Data Challenge

A major challenge when using the BJTU-RAO dataset is the lack of a standardized train/test split. Different studies often create their own splits (random splits, leakage-risky splits, etc.), making direct comparison of reported performance difficult.

This repository provides a reproducible evaluation pipeline by linking the publicly available **BJTU-RAO Bogie dataset** with the **PHM Beijing Data Challenge** benchmark protocol.

Table 1. Recommended train-test split for BJTU-RAO dataset.
|   Set | Sample Number | Load |
|-------------:|:----------------------|:---|
|            Train | 7,8,9 | -10 kN |
|            Test | 1,2,3,4,5,6 | 0, 10 kN |

### Updates

* **05/08/2026** - Successfully mapped 294/306 PHM test samples
* **11/08/2026** - Based on the consistent pattern, BJTU samples 1-6 are used for PHM test samples. We can infer that the same is true for the remaining 12 unmapped samples. Thus, only BJTU samples 7-9 should be used for training to avoid the train/test data leakage.

## How is the mapping done?

Table 2. First few mapping examples.
|   PHM Sample | Label                 | BJTU Sample   |   Start |    End |
|-------------:|:----------------------|:--------------|--------:|-------:|
|            1 | M0_G1+G5_LA0_RA0      | Sample_3      |  338000 | 529999 |
|            2 | M4_G3_LA0_RA0         | Sample_4      |  338000 | 529999 |
|            3 | M0_G1_LA0_RA0         | Sample_4      |  338000 | 529999 |
|            5 | M0_G0_LA1+LA2+LA4_RA0 | Sample_6      |  338000 | 529999 |
|            6 | M3_G0_LA0_RA0         | Sample_1      |  338000 | 529999 |

### Idea

Instead of creating a new random split of BJTU-RAO data, users can:

1. Train models using the original BJTU-RAO recordings that are not used in PHM test set, i.e. BJTU samples 7,8,9 (load = -10kN).
2. Use the PHM Beijing Data Challenge test samples as a fixed benchmark evaluation set, i.e. BJTU samples 1-6.
3. Compare results using the [official PHM data challenge](https://2024.icphm.org/) labels and scoring protocol using Z metric:

$$
Z = 0.4 \times \text{Accuracy} + 0.2 \times \text{Precision} + 0.2 \times \text{Recall} + 0.2 \times F_1
$$

This enables fairer comparison between methods while preserving the larger scale and accessibility of the BJTU-RAO dataset.

### Dataset Relationship

The PHM Beijing dataset (data challenge 2024) is a subset of BJTU-RAO dataset. 

Three (3) channels were removed in the PHM Beijing dataset:

| Channel | Deployment Location | Signal Type | Unit |
|---------|---------------------|-------------|------|
| CH10 | Motor (shaft) | Rotational speed | V |
| CH20 | Left axle box (adjacency) | Sound intensity | Pa |
| CH24 | Right axle box (adjacency) | Sound intensity | Pa |

### Datasets

| Dataset | Download | Notes |
|---------|----------|-------|
| BJTU-RAO Bogie Dataset | [Google Drive](https://drive.google.com/drive/folders/1RlZvFw-v07VvsL2Ni9cS7iFrTPDIhn2r?usp=sharing) | Official release |
| PHM Beijing Dataset | [Baidu Netdisk](https://pan.baidu.com/s/1yrna6ZFpEsvm9CVVIuwmcw?pwd=DATA#list/path=%2FPHM%20data%20challenge%2FFinal%20stage%2FData_Final_Stage) | Registration may be required |

### Why use this train-test split?

- Avoids arbitrary train/test splits.
- Enables reproducible comparison with PHM Beijing challenge results.
- Allows existing BJTU-RAO based methods to be evaluated under a common benchmark.
- Reduces ambiguity caused by different preprocessing and splitting strategies.

### Notes

The mapping scripts do not redistribute any dataset files. Users must obtain BJTU-RAO and PHM Beijing datasets from their original sources and run the provided scripts locally.

Initially, we only recovered mappings for 294 of 306 PHM Test samples. The remaining 12 samples, belonging to fault classes M0_G2_LA0_RA0 and M1_G5_LA1_RA1, could not be matched exactly to the public BJTU-RAO release using our methodology. Fortunately, due to consistent pattern, we can infer that the remaining 12 PHM test samples belong to samples 1-6 of BJTU-RAO.


