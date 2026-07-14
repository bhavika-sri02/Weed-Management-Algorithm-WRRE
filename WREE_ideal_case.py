''' 
This program takes each image and calculates the cost of weeding
as per WRRE algorithm by finding the percentage of weed and on the 
basis of that it selects the suitable method.

These images were used in the paper to provide samples
 1. image = cv2.imread("weed_1.jpg") #6%
 2. image = cv2.imread("weed_2.jpg") #40%
 3. image = cv2.imread("weed_3.jpg") #57%
 4. image = cv2.imread("weed_4.jpg") #85% 

Change the path of image to select a new image  
'''

import cv2
import numpy as np
import matplotlib.pyplot as plt

image = cv2.imread(r"samples\weed_1.jpg") 
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  # Convert to RGB

# Convert to HSV and filter green colors (assuming weeds are green)
hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

lower_green = np.array([35, 40, 40])  # can be adjusted based on the weed color
upper_green = np.array([70, 255, 255])

# Create binary mask
mask = cv2.inRange(hsv, lower_green, upper_green)

# Convert mask to binary dataset (0 for weed [black], 1 for non-weed [white])
binary_dataset = (mask == 0).astype(int)

# Calculate percentage of weed (0s) and non-weed (1s)
total_pixels = binary_dataset.size
weed_pixels = np.sum(binary_dataset == 0)
weed_percentage = (weed_pixels / total_pixels) * 100

# *******************************************************************************************

# CALCULATION OF COST USING WRRE

# Categorized Cost Calculation (Using Table)
if 0 <= weed_percentage < 30:
    category = "A"
    technique = "Manual/Robot Hoeing"
    cost = {"Labor": 831, "Machinery": 375, "Herbicides": 0, "Total": 1206}  # Robot Hoeing + Hand Hoeing
elif 30 <= weed_percentage < 50:
    category = "B"
    technique = "Mechanical/Tractor Hoeing"
    cost = {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317}  # Tractor Hoe + Hand Hoe
elif 50 <= weed_percentage < 80:
    category = "C"
    technique = "Tractor Hoeing and Spot Spraying"
    cost = {"Labor": 36, "Machinery": 375, "Herbicides": 39, "Total": 450}  # Spot Spraying + Tractor Hoe
else:
    category = "D"
    technique = "Chemical/Broadcast Spraying"
    cost = {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357}  # Broadcast Spraying


img= weed_percentage
cimg=0
chem=357
mech=2317
man=1206
mech_chem=450
if (img>=0.0 and img<30.0):
    cimg=man*img/100.0
elif (img>=30.0 and img<50.0):
     cimg=mech*img/100.0
elif (img>=50.0 and img<80.0):
    cimg=mech_chem*img/100.0
elif (img>=80.0):
    cimg=chem*img/100.0

# Uncategorized Cost Calculation (Using a Weighted Average)
costs_table = {
    "BS": {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357},  # Broadcast Spraying
    "TH+HH": {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317},  # Tractor Hoe + Hand Hoe
    "RH+HH": {"Labor": 831, "Machinery": 375, "Herbicides": 0, "Total": 1206},  # Robot Hoeing + Hand Hoeing
    "SS+TH": {"Labor": 36, "Machinery": 375, "Herbicides": 39, "Total": 450},  # Spot Spraying + Tractor Hoe
}

# Weighted cost calculation (assuming a linear blend across techniques)
uncategorized_cost = {
    "Labor": (weed_percentage / 100) * costs_table["BS"]["Labor"] + (1 - weed_percentage / 100) * costs_table["TH+HH"]["Labor"],
    "Machinery": (weed_percentage / 100) * costs_table["BS"]["Machinery"] + (1 - weed_percentage / 100) * costs_table["TH+HH"]["Machinery"],
    "Herbicides": (weed_percentage / 100) * costs_table["BS"]["Herbicides"] + (1 - weed_percentage / 100) * costs_table["TH+HH"]["Herbicides"],
}
uncategorized_cost["Total"] = sum(uncategorized_cost.values())

# *******************************************************************************************

# Display results along with the Original image and its Binary Mask

plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
plt.imshow(image)
plt.title("Original Image")

# Convert binary dataset to grayscale (0=black for weed, 255=white for non-weed)
visual_mask = (binary_dataset * 255).astype(np.uint8)

plt.subplot(1, 2, 2)
plt.imshow(visual_mask, cmap="gray")
plt.title(f"Weed Mask (Black = Weed)\nWeed: {weed_percentage:.2f}% ({category})\n"
          f"Technique: {technique}\n"
          f"Total Cost (Categorized): €{cimg:.2f}\n"
          # f"Total Cost (Categorized): €{cost['Total']}\n"
          f"Total Cost (Uncategorized): €{uncategorized_cost['Total']:.2f}")

plt.show()

# *******************************************************************************************

# Print details

print(f"Weed Percentage: {weed_percentage:.2f}%")
print(f"Category: {category}")
print(f"Suggested Technique: {technique}")
print("\nCategorized Cost (Based on Table):")
print(f"  Labor: €{cost['Labor']}")
print(f"  Machinery: €{cost['Machinery']}")
print(f"  Herbicides: €{cost['Herbicides']}")
print(f"  Total Cost: €{cost['Total']}")

print("\nUncategorized Cost (Weighted Average Calculation):")
print(f"  Labor: €{uncategorized_cost['Labor']:.2f}")
print(f"  Machinery: €{uncategorized_cost['Machinery']:.2f}")
print(f"  Herbicides: €{uncategorized_cost['Herbicides']:.2f}")
print(f"  Total Cost: €{uncategorized_cost['Total']:.2f}")

# *******************************************************************************************

# Cost Difference Analysis

cost_difference = abs(cost["Total"] - uncategorized_cost["Total"])
print(f"\nDifference between Categorized and Uncategorized Cost: €{cost_difference:.2f}")
