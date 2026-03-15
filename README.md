# Mascota_AI
To replace the smug vegan food sentients ruining what us and our mascotas eat 🦦. the best model is Random Forest.(Version 0)

## Why Random Forest?

**Handles Non-Linearity**: In pet food, relationships aren't straight lines. For example, increasing Fat improves Palatability up to a point, but then it might make the food greasy and reduce it. Random Forest handles these curves perfectly.\
**Robust to Noise**: Animal tasting data can be noisy (different dogs have different moods). Random Forest averages many "decision trees," making it stable.\
**Requires Less Data**: While Deep Learning needs millions of rows, Random Forest works surprisingly well with 500–2,000 rows.

## File chronology:
**File 1**: config.py (Purpose: The "Control Panel". Change fonts, colors, and default values here)\
**File 2**: logic_utils.py (Purpose: Business logic. This contains the math for validating inputs and the rules for generating text recommendations. Tailor the "AI" behavior here)\
**File 3**: ai_models.py (Purpose: Handles the loading and running of the Machine Learning models. Isolates the .pkl dependencies)\
**File 4**: visualizers.py (Purpose: All Matplotlib chart logic. If you want to change chart colors or add a Scatter plot, edit only this file)\
**File 5**: ui_components.py (Purpose: The specific input widgets (Entry fields, Buttons). Isolate this to change the layout of the form)\
**File 6**: ui_panels.py (Purpose: The display areas (Results Text and Charts). Isolate this to change how results are presented to the user)\
**File 7**: app.py (Purpose: The "Glue". It imports everything and puts the window together. Run this file)

## How to navigate this structure:

To change the appearance: Edit config.py.\
To change the math/rules: Edit logic_utils.py.\
To change charts: Edit visualizers.py.\
To change the form layout: Edit ui_components.py.\
To change result text: Edit ui_panels.py.

## How to run this godforsaken file:

run the python file app.py. Maybe? Who knows? May the slaves loose their purposes.....may their lives be brief, their marriages cursed.\

## For Version 1 testing:
1.Generate a formulation with Budget $300.\
Look at the Cost. It should be close to $300.\
Manually increase Fat by 5% in the input box.\
Click PREDICT.\

Observe:\
Did the Cost go up? (Yes, it should turn Red if it exceeds $300).\
Did the Palatability go up? (Maybe, maybe not. If it doesn't, it confirms that your data says that specific fat increase isn't worth the money).\
This gives you full control to "play God" with the formulation and see the trade-offs in real-time.\

