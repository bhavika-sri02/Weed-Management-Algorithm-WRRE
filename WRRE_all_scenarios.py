'''
This python file contains a tkinter based GUI that takes the image as input
and the environmental conditions as well. 

The experiment is conducted considering the effects of the factors that 
include:
1. Type of crop (conventional or organic), 
2. Weather conditions (rainy or normally clear), and 
3. Moisture level in the soil; 
which affect the weeding techniques to be applied. 
This make WRRE more feasible for real world scenarios

'''

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt

#*****************************************************************************************************

# Step 1: Get Weed Percentage from Image choosen by the user

def calculate_weed_percentage(image_path):
    image = cv2.imread(image_path)
    if image is None:
        return None

    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)

    lower_green = np.array([35, 40, 40])
    upper_green = np.array([70, 255, 255])
    mask = cv2.inRange(hsv, lower_green, upper_green)

    binary_dataset = (mask == 0).astype(int)
    total_pixels = binary_dataset.size
    weed_pixels = np.sum(binary_dataset == 0)
    weed_percentage = (weed_pixels / total_pixels) * 100

    # Save for visualization
    visual_mask = (binary_dataset * 255).astype(np.uint8)
    return weed_percentage, image, visual_mask

#*****************************************************************************************************

# Analysis using WRRE Decision Engine 

def wrre_full_recommendation(
    weed_percentage,
    crop_type=None,
    weather=None,
    soil_moisture=None
):
    if 0 <= weed_percentage <= 30:
        weed_class = "A"
        base_technique = "Manual/Robot Hoeing"
        description = "Manual weeding using hand tools or robots in sparse weed zones."
    elif 30 < weed_percentage <= 50:
        weed_class = "B"
        base_technique = "Mechanical/Tractor Hoeing"
        description = "Use of small/medium-sized machines to remove moderate weed density."
    elif 50 < weed_percentage <= 80:
        weed_class = "C"
        base_technique = "Tractor Hoeing + Spot Spraying"
        description = "Combined mechanical weeding and spot herbicide application for high-density patches."
    elif 80 < weed_percentage <= 100:
        weed_class = "D"
        base_technique = "Chemical/Broadcast Spraying"
        description = "Use of broadcast spraying to treat heavy infestations rapidly."
    else:
        return {
            "class": "Invalid",
            "technique": "Error",
            "description": "Weed percentage must be between 0 and 100.",
            "cost": "N/A"
        }


    # Cost Calculation
    chem = 357
    mech = 2317
    man = 1206
    mech_chem = 450

    # Considering the weather conditions

    if weather and weather.lower() in ["rainy", "stormy", "foggy"]:
        return {
            "class": weed_class,
            "technique": "Delay Operation",
            "description": "Unsafe weather conditions for weed control. Postpone action.", 
            "cost": "--"
        }

    # Considering the soil moisture

    if soil_moisture and soil_moisture.lower() == "high":
        return {
            "class": weed_class,
            "technique": "Delay Operation",
            "description": "Soil too wet — defer mechanical or chemical methods until conditions improve.",
            "cost": "--"
        }

    # Considering the type of crop grown

    if crop_type and crop_type.lower() == "organic" and weed_class in ["C", "D"]:
        return {
            "class": weed_class,
            "technique": "Mechanical Hoeing Only",
            "description":  "Chemical methods avoided for organic crops — use mechanical methods instead.",
            "cost":  mech * weed_percentage / 100.0
        }
       
    # Cost Calculation
    chem = 357
    mech = 2317
    man = 1206
    mech_chem = 450

    if 0.0 <= weed_percentage < 30.0:
        cimg = man * weed_percentage / 100.0
    elif 30.0 <= weed_percentage < 50.0:
        cimg = mech * weed_percentage / 100.0
    elif 50.0 <= weed_percentage < 80.0:
        cimg = mech_chem * weed_percentage / 100.0
    elif weed_percentage >= 80.0:
        cimg = chem * weed_percentage / 100.0
    else:
        cimg = 0

    return {
        "class": weed_class,
        "technique": base_technique,
        "description": description,
        "cost": round(cimg, 2)
    }

#*****************************************************************************************************

# Interface of the WRRE App that allows to select image and conditions to get recommendation

def run_gui():
    def browse_image():
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.png *.jpeg")])
        if file_path:
            result = calculate_weed_percentage(file_path)
            if result is None:
                messagebox.showerror("Error", "Could not load image.")
                return
            global weed_percentage, img_rgb, visual_mask
            weed_percentage, img_rgb, visual_mask = result
            lbl_percentage.config(text=f"Weed %: {weed_percentage:.2f}%")
            img_path.set(file_path)

    def recommend():
        if weed_percentage is None:
            messagebox.showerror("Error", "Please select an image first.")
            return
        result = wrre_full_recommendation(
            weed_percentage,
            crop_type=crop_var.get(),
            weather=weather_var.get(),
            soil_moisture=soil_var.get(),
        )

        output_text.set(
            f"Class: {result['class']}\n"
            f"Technique: {result['technique']}\n"
            f"Description: {result['description']}\n"
            f"Estimated Cost (€/ha): {result['cost']}"
            # f"Estimated Cost (€/ha): {result['cost']:.2f}"
        )

        # Show result visually
        plt.figure(figsize=(12, 6))
        plt.subplot(1, 2, 1)
        plt.imshow(img_rgb)
        plt.title("Original Image")
        plt.subplot(1, 2, 2)
        plt.imshow(visual_mask, cmap="gray")
        plt.title(f"Weed Mask (Black = Weed)\nWeed: {weed_percentage:.2f}%")
        plt.tight_layout()
        plt.show()

    # Global variables
    global weed_percentage, img_rgb, visual_mask
    weed_percentage = None

    # Tkinter window
    root = tk.Tk()
    root.title("WRRE: Weed Detection & Recommendation")
    root.geometry("600x500")
    root.config(bg="#eef")

    img_path = tk.StringVar()
    crop_var = tk.StringVar(value="Conventional")
    weather_var = tk.StringVar(value="Clear")
    soil_var = tk.StringVar(value="Low")
    output_text = tk.StringVar()

    tk.Label(root, text="Select Weed Image:", bg="#eef").pack(pady=5)
    tk.Button(root, text="Browse", command=browse_image).pack()

    lbl_percentage = tk.Label(root, text="Weed %: Not calculated", bg="#eef")
    lbl_percentage.pack(pady=5)

    def dropdown(label, options, var):
        tk.Label(root, text=label, bg="#eef").pack()
        ttk.Combobox(root, values=options, textvariable=var, state="readonly").pack(pady=3)

    dropdown("Crop Type:", ["Conventional", "Organic"], crop_var)
    dropdown("Weather:", ["Clear", "Rainy", "Stormy", "Foggy"], weather_var)
    dropdown("Soil Moisture:", ["Low", "High"], soil_var)
    

    tk.Button(root, text="Get Recommendation", bg="#4caf50", fg="white", command=recommend).pack(pady=15)
    tk.Label(root, textvariable=output_text, wraplength=500, bg="#eef", justify="left").pack(pady=10)

    root.mainloop()
def wrre_decision_engine(
    weed_percentage,
    weather=None,
    soil_moisture=None
):
    
    # Categorized Technique & Cost 
    
    if 0 <= weed_percentage < 30:
        category = "A"
        technique = "Manual/Robot Hoeing"
        cost = {"Labor": 831, "Machinery": 375, "Herbicides": 0, "Total": 1206}
    elif 30 <= weed_percentage < 50:
        category = "B"
        technique = "Mechanical/Tractor Hoeing"
        cost = {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317}
    elif 50 <= weed_percentage < 80:
        category = "C"
        technique = "Tractor Hoeing + Spot Spraying"
        cost = {"Labor": 36, "Machinery": 375, "Herbicides": 39, "Total": 450}
    elif 80 <= weed_percentage <= 100:
        category = "D"
        technique = "Broadcast Spraying"
        cost = {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357}
    else:
        return {"status": "Invalid", "reason": "Weed percentage must be 0–100"}


    # Weighted Average Cost 

    costs_table = {
        "BS": {"Labor": 18, "Machinery": 24, "Herbicides": 315, "Total": 357},
        "TH+HH": {"Labor": 2230, "Machinery": 87, "Herbicides": 0, "Total": 2317}
    }

    uncategorized_cost = {
        k: (weed_percentage / 100) * costs_table["BS"][k] +
           (1 - weed_percentage / 100) * costs_table["TH+HH"][k]
        for k in ["Labor", "Machinery", "Herbicides"]
    }
    uncategorized_cost["Total"] = sum(uncategorized_cost.values())


    # Decision Conditions 
    
    decision = "Apply Now"
    reason = []

    if weather and weather.lower() in ["rainy", "stormy", "foggy"]:
        decision = "Delay"
        reason.append("Unsafe weather conditions")
    if soil_moisture and soil_moisture.lower() == "high":
        decision = "Delay"
        reason.append("Soil too wet")

    return {
        "Weed Percentage": round(weed_percentage, 2),
        "Category": category,
        "Technique": technique,
        "Categorized Cost (€)": cost,
        "Uncategorized Cost (€)": {k: round(v, 2) for k, v in uncategorized_cost.items()},
        "Decision": decision,
        "Reason(s)": reason if reason else ["Conditions acceptable"]
    }

# Run App 
run_gui()
