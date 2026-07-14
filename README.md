# 🌱 Weed Removal Recommendation Engine (WRRE)

> AI-powered decision support system for precision agriculture using computer vision and intelligent weed management.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white)
![Research](https://img.shields.io/badge/Research-Springer%20Publication-success)
![Status](https://img.shields.io/badge/Status-Published-success)
![Domain](https://img.shields.io/badge/Domain-Precision%20Agriculture-228B22)

## 📖 Overview

![Graphical Abstract](assets/graphical_abstract.jpg)

Weed management is one of the most critical challenges in agriculture. Conventional methods such as blanket herbicide spraying and manual weeding are often expensive, labor-intensive, and environmentally harmful.

This repository contains the implementation of the **Weed Removal Recommendation Engine (WRRE)**, an AI-driven decision support system developed for **precision agriculture**.

WRRE combines **computer vision**, **image processing**, and **machine learning** to estimate weed density from crop images and recommend the most suitable weed management strategy for localized areas instead of treating the entire field uniformly.

The objective is to improve agricultural sustainability by reducing unnecessary herbicide usage, lowering operational costs, and optimizing resource utilization.

---

## 🎯 Features

- 🌾 Weed detection using computer vision
- 📊 Binary weed mask generation
- 📈 Weed density estimation
- 🤖 AI-based recommendation engine
- 🌍 Precision agriculture approach
- 💰 Cost analysis of different weed removal techniques
- 🌱 Sustainable and environmentally friendly recommendations

---

## ▶️ Workflow

![Workflow](assets/workflow.jpg)

---
## 🧠 Methodology

The proposed framework follows these stages:

```
Crop Image
      │
      ▼
Image Preprocessing
      │
      ▼
Binary Weed Mask Generation
      │
      ▼
Weed Density Calculation
      │
      ▼
WRRE Recommendation Engine
      │
      ▼
Recommended Weed Removal Technique
```

The recommendation engine classifies weed density into four categories and recommends the most appropriate intervention.

| Weed Density | Recommendation |
|--------------|----------------|
| 0–30% | Manual / Robot Hoeing |
| 30–50% | Mechanical / Tractor Hoeing |
| 50–80% | Tractor Hoeing + Spot Spraying |
| 80–100% | Targeted Chemical Spraying |

For real-world deployment, recommendations are further refined using:

- Crop type
- Weather conditions
- Soil moisture

---

## 🛠️ Technologies Used

- Python
- OpenCV
- NumPy
- Matplotlib
- Scikit-learn
- Visual Studio Code

---

## 📂 Project Structure

```
WRRE/
│
├── annotate_img/                  # Manually annotated weed images
├── gt_masks/                      # Ground truth binary weed masks
├── images/                        # Original crop field images
├── pred_masks/                    # Predicted weed segmentation masks
├── samples/                       # Sample outputs and visualizations
├── assets/                        # Contains workflow and graphical abstract
│
├── WREE_ideal_case.py             # WRRE implementation for ideal environmental conditions
├── WRRE_all_scenarios.py          # WRRE implementation considering real-world environmental factors
├── WRRE_multiple_images.py        # Batch processing of multiple crop images
├── all_mask_compare.py            # Evaluates predicted masks against ground truth
├── image_compare_mask.py          # Visual comparison of original image, ground truth, and prediction
│
├── sample_result.csv              # Sample recommendation results
├── weed_detection_results.csv     # Weed detection and evaluation results
│
├── README.md
└── requirements.txt
```
---

## 📊 Performance

The proposed approach achieved:

| Metric | Score |
|---------|--------|
| Accuracy | 97.47% |
| Precision | 92.59% |
| Recall | 93.70% |
| F1 Score | 93.07% |
| IoU | 87.38% |

These results demonstrate reliable weed segmentation and support accurate recommendation generation.

---

## 🌍 Applications

- Precision Agriculture
- Smart Farming
- Sustainable Weed Management
- Agricultural Decision Support
- Computer Vision in Agriculture
- AI for Environmental Sustainability

---

## 📚 Publication

This repository accompanies the research paper:

**Automated Weed Management in Agriculture: The Weed Removal Recommendation Engine (WRRE)**

*International Journal of System Assurance Engineering and Management (Springer Nature), 2026.*

DOI:
https://doi.org/10.1007/s13198-026-03333-6

If you use this work in your research, please cite:

```bibtex
@article{Singhal2026WRRE,
  title={Automated weed management in agriculture: the weed removal recommendation engine (WRRE)},
  author={Singhal, Ritu and Srivastava, Bhavika and Singhal, Ishita and Singhal, Ananya},
  journal={International Journal of System Assurance Engineering and Management},
  year={2026},
  publisher={Springer Nature},
  doi={10.1007/s13198-026-03333-6}
}
```

---

## 🚀 Future Work

- UAV-based weed monitoring
- Real-time robotic weed removal
- Deep learning segmentation (U-Net, Mask R-CNN)
- Transformer-based weed detection
- Edge AI deployment
- IoT integration for smart farming

---

## 👩‍💻 Author

**Bhavika Srivastava**

Computer Science | Artificial Intelligence | Machine Learning | Computer Vision | Precision Agriculture

GitHub: https://github.com/bhavika-sri02

---

## ⭐ Acknowledgement

This repository is the implementation accompanying our published research on AI-driven precision agriculture. The work aims to contribute toward sustainable farming through intelligent decision support systems.
