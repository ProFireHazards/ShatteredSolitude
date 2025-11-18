import pickle
# Define colors
red = (1.0, 0.0, 0.0)      # Red
orange = (1.0, 0.5, 0.0)   # Orange
yellow = (1.0, 1.0, 0.0)   # Yellow
green = (0.0, 1, 0.0)    # Green
blue = (0.0, 0.5, 1.0)     # Blue
indigo = (0.294, 0.0, 0.51) # Indigo
violet = (0.933, 0.51, 0.933) # Violet
black = (0.0, 0.0, 0.0)    # Black
day = (0.01, 0.0, 0.0) # Day/night cycle blue
dusk = (0.0, 0.0, 0.01)# Day/night cycle orange

print("Skys: red, orange, yellow, green, blue, indigo, violet, black, day, dusk")
skydat = input("Sky Color: ")

print("Fog Levels: 0, 1, 2, 3")
fogdat = input("Fog Level: ")

print("Mouse Enabled: True, False")
mouseen = input("Mouse: ")

print("Intro Poem: True, False")
poemdat = input("Poem: ")

# Open a file in write mode (that's 'wb' for 'write binary')
with open('sky.data', 'wb') as file:
    pickle.dump(skydat, file)
    
with open('fog.data', 'wb') as file:
    pickle.dump(int(fogdat), file)
    
with open('mouse.data', 'wb') as file:
    pickle.dump(mouseen, file)
    
with open('poem.data', 'wb') as file:
    pickle.dump(poemdat, file)


print("Data saved successfully!")

import os
import importlib.util

def check_library_installed(module_name):
    spec = importlib.util.find_spec(module_name)
    return spec is not None

def check_libraries_installed():
    libraries = ["pygame", "OpenGL", "numpy"]
    for lib in libraries:
        if not check_library_installed(lib):
            return False
    return True

def install_libraries():
    # Check if the OS is Windows
    if os.name in ('nt', 'dos'):
        # Execute the pip install command for Windows
        os.system("pip install pygame pyopengl numpy")
    else:
        # Assume it's Linux or something else
        # Execute the pip install command for Linux
        os.system("pip install pygame pyopengl numpy")
    # Sit back and watch the magic happen!
    print("Libraries installed successfully!")

if __name__ == "__main__":
    # Check if libraries are installed
    if not check_libraries_installed():
        # If not installed, install them
        install_libraries()