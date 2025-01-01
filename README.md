# Approach

Because I only had 7 days for this challenge, I chose to go with python because of its vast set of libraries and ease of 
implementation. I chose PyQt for the GUI because I was most familiar with it. The minimization problem reminded me of a
talk about integer liner programming. In my search for a tool that works natively with integers, I found Googles OR Tools

# Optimizations

This code is more a prototyp than a finished app, so there are a lot of possible optimizations. 
The main slowdowns are the GUI elements, so I only loaded 25 games. Reusing the widgets instead of reloading everything 
would probably help.
The biggest optimization would probably be to 
rewrite this in C++ or Java. The program could also use the same core library because they are cross-platform.

# How to run
Needed:
python 3.12 \
pip install requirements.txt \
python main.py