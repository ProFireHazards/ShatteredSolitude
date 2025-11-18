import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.arrays import vbo
import random
import pickle
from math import cos, radians, sin
import time
import pygame.mixer
import numpy as np
# I am very inexperianced and ChatGPT helped with a lot of this code,
# please open settings.py first and fill out the thingy

#P.S. I know the collision is bugged, I have no idea how to fix it, ive spent forever trying.

#DONT CHANGE
#----------------------------
landscape_vbo = None
redb = 0.8
greenb = 0.9
blueb = 0.79
reda = redb + random.uniform(0.01, 0.2)
greena = greenb + random.uniform(0.01, 0.2)
bluea = blueb - random.uniform(0.01, 0.02)
#----------------------------

# Set the desired FPS
target_fps = 100
clock = pygame.time.Clock()
bob_speed = 0  # You can adjust the bobbing speed as needed
landscape = []
landscape_size = 400  # Adjust the size of the landscape
direction_down = [0, -0.1, 0]
direction_up = [0, 0.1, 0]
max_distance = 1
devidea = landscape_size / 10
amplitude = landscape_size / devidea
frequency = landscape_size / devidea
amplitude = amplitude
frequency = frequency

#Feild of Veiw
FOV = 10 #10 is the best
FOV2 = FOV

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
# Load sky color
try:
    with open('sky.data', 'rb') as file:
        skydat = pickle.load(file)
    print("Sky color loaded successfully!")
except FileNotFoundError:
    print("Sky color file not found.")
    # Use default sky color or handle the absence of the file accordingly
    skydat = "dusk"  # Example default sky color

# Load fog level
try:
    with open('fog.data', 'rb') as file:
        fogdat = pickle.load(file)
    print("Fog level loaded successfully!")
except FileNotFoundError:
    print("Fog level file not found.")
    # Use default fog level or handle the absence of the file accordingly
    fogdat = 0  # Example default fog level

# Load mouse setting
try:
    with open('mouse.data', 'rb') as file:
        mouseen = pickle.load(file)
    print("Mouse setting loaded successfully!")
except FileNotFoundError:
    print("Mouse setting file not found.")
    # Use default mouse setting or handle the absence of the file accordingly
    mouseen = "False"  # Example default mouse setting

# Load mouse setting
try:
    with open('poem.data', 'rb') as file:
        poemdat = pickle.load(file)
    print("Poem setting loaded successfully!")
except FileNotFoundError:
    print("Poem setting file not found.")
    # Use default mouse setting or handle the absence of the file accordingly
    poemdat = "True"  # Example default mouse setting
#Sky settings

if skydat == "day":
        skycolor = day
if skydat == "dusk":
        skycolor = dusk
if skydat == "black":
        skycolor = black
if skydat == "red":
        skycolor = red
if skydat == "orange":
        skycolor = orange
if skydat == "yellow":
        skycolor = yellow
if skydat == "green":
        skycolor = green
if skydat == "blue":
        skycolor = blue
if skydat == "indigo":
        skycolor = indigo
if skydat == "violet":
        skycolor = violet


# Mouse settings
if mouseen == "True":
    mousecontrol = True
if mouseen == "true":
    mousecontrol = True
if mouseen == "False":
    mousecontrol = False
if mouseen == "false":
    mousecontrol = False

#Fog intensity
foggy = fogdat # 0 - 3

#Intro Poem
if poemdat == "True":
    intro = True
if poemdat == "true":
    intro = True
if poemdat == "False":
    intro = False
if poemdat == "false":
    intro = False


# Now you can use the loaded settings (skydat, fogdat, mouseen) in your application
print("Loaded Sky Color:", skydat)
print("Loaded Fog Level:", fogdat)
print("Loaded Mouse Enabled:", mouseen)
tick = 1
# Sound stuff
songs = "songs/AETHER.mp3", "songs/TORSION.mp3", "songs/SPRING OF DECEPTION.mp3","songs/PELAGIC.mp3", "songs/No Indication.mp3"

song = random.choice(songs)
if skycolor == red:
    song = "songs/Hotlanta.mp3"
pygame.mixer.init()
step_sound = pygame.mixer.Sound('step.mp3')
if intro == True:
    poem = pygame.mixer.Sound('extra shit/Poem.mp3')
    poem.play()
step_sound.set_volume(0.5)
pygame.mixer.music.load(song)
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

#Other stuff
def fbm(x, z, octaves=6, persistence=0.5):
    total = 0
    frequency = 1
    amplitude = 1
    for _ in range(octaves):
        total += noise(x * frequency, z * frequency) * amplitude
        frequency *= 2
        amplitude *= persistence
    return total



def noise(x, z):
    return sin(x / frequency) + sin(z / frequency)
def wall_collision():
    global camera_position, player_height, landscape_size

    # Check if the player is colliding with the walls
    x, y, z = camera_position

    # Check X-axis boundaries
    if x < -landscape_size:
        x = -landscape_size
    elif x > landscape_size:
        x = landscape_size

    # Check Z-axis boundaries
    if z < -landscape_size:
        z = -landscape_size
    elif z > landscape_size:
        z = landscape_size

    # Update the camera position
    camera_position = [x, y, z]

def generate_landscape():
    step = 5
    global frequency
    global amplitude
    
    for x in range(-landscape_size, landscape_size):
        for z in range(-landscape_size, landscape_size):
            y1 = amplitude * noise(x / frequency, z / frequency)
            y2 = amplitude * noise((x + step) / frequency, z / frequency)
            y3 = amplitude * noise((x + step) / frequency, (z + step) / frequency)
            y4 = amplitude * noise(x / frequency, (z + step) / frequency)
            landscape.append([(x, y1, z), (x + step, y2, z), (x + step, y3, z + step), (x, y4, z + step)])
    # Clear existing VBO if any
    global landscape_vbo
    if landscape_vbo:
        landscape_vbo.delete()

    # Flatten the landscape list for VBO
    flat_landscape = [vertex for quad in landscape for vertex in quad]
    landscape_vbo = vbo.VBO(np.array(flat_landscape, 'f'))
def noise(x, z):
    return random.uniform(-2, 2) * (1 / (1 + x ** 2 + z ** 2))

def generate_landscape_once():
    global landscape
    landscape = []
    generate_landscape()

def load_texture(filename):
    texture_surface = pygame.image.load(filename)
    texture_data = pygame.image.tostring(texture_surface, "RGBA", 1)
    width, height = texture_surface.get_size()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, texture_data)

    return texture_id


x_rotation, y_rotation = 0, 0
camera_position = [0.0, -3, -25]

def set_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, [0, 10, 0])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [3, 3, 3, 3])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [10, 10, 10, 10])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1, 1, 1, 1])

def draw_landscape():
    global landscape_vbo
    if not landscape_vbo:
        return

    landscape_vbo.bind()
    try:
        glEnableClientState(GL_VERTEX_ARRAY)
        glVertexPointer(3, GL_FLOAT, 0, landscape_vbo)
        glEnableClientState(GL_NORMAL_ARRAY)
        glNormalPointer(GL_FLOAT, 0, landscape_vbo)
        glDrawArrays(GL_QUADS, 0, len(landscape_vbo))
    finally:
        landscape_vbo.unbind()
        glDisableClientState(GL_VERTEX_ARRAY)
        glDisableClientState(GL_NORMAL_ARRAY)


x_rotation, y_rotation = 0, 0
camera_position = [0, 2, 0]

def cube():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glEnable(GL_DEPTH_TEST)  # Enable depth testing
    glPushMatrix()
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)

    # Apply rotation
    glRotatef(x_rotation, 1, 0, 0)
    glRotatef(y_rotation, 0, 1, 0)

    # Apply translation
    glTranslatef(*camera_position)
    draw_landscape()
    glPopMatrix()
    pygame.display.flip()

def get_player_height():
    # Get the player's current position
    x, y, z = camera_position

    # Find the corresponding quad in the landscape
    quad_index = int((x + landscape_size) * 2) + int((z + landscape_size))
    if 0 <= quad_index < len(landscape):
        quad = landscape[quad_index]

        # Calculate the player's height based on the terrain's height
        player_height = max(quad[0][1], quad[1][1], quad[2][1], quad[3][1])

        return player_height

    return 4  # Default height if the player is outside the landscape bounds

player_height = 4
def ray_cast(position, direction, max_distance):
    # Normalize the direction vector
    direction = direction_down

    # Initialize the ray origin and direction
    ray_origin = position
    ray_direction = direction

    # Iterate along the ray
    for t in range(int(max_distance)):
        # Calculate the current position along the ray
        current_position = [ray_origin[i] + t * ray_direction[i] for i in range(3)]

        # Check for terrain intersection
        intersection_height = get_terrain_height(current_position[0], current_position[2])

        if current_position[1] <= intersection_height:
            return current_position

    return None  # No intersection within the specified distance
def ray_cast2(position, direction, max_distance):
    # Normalize the direction vector
    direction = direction_up

    # Initialize the ray origin and direction
    ray_origin = position
    ray_direction = direction

    # Iterate along the ray
    for t in range(int(max_distance)):
        # Calculate the current position along the ray
        current_position = [ray_origin[i] + t * ray_direction[i] for i in range(3)]

        # Check for terrain intersection
        intersection_height = get_terrain_height(current_position[0], current_position[2])

        if current_position[1] <= intersection_height:
            return current_position

    return None  # No intersection within the specified distance

def get_terrain_height(x, z):
    # Find the corresponding quad in the landscape
    quad_index = int((x + landscape_size) * 2) + int((z + landscape_size))
    if 0 <= quad_index < len(landscape):
        quad = landscape[quad_index]

        # Calculate the terrain height at the specified position
        terrain_height = max(quad[0][1], quad[1][1], quad[2][1], quad[3][1])

        return terrain_height

    return 0.0  # Default height if outside the landscape bounds
def export_to_obj(filename, landscape):
    with open(filename, 'w') as f:
        for quad in landscape:
            # Export each vertex of the quad
            for vertex in quad:
                f.write(f'v {vertex[0]} {vertex[1]} {vertex[2]}\n')

        # Convert quads to triangles
        num_vertices = len(landscape) * 4
        for i in range(1, num_vertices + 1, 4):
            # Define triangles from quad vertices
            f.write(f'f {i} {i+1} {i+2}\n')
            f.write(f'f {i+2} {i+3} {i}\n')
print("Created in memory of my beloved pigeon Sir Encephalous the Great.")
def main():
    clock.tick(target_fps)
    global x_rotation, y_rotation, bob_speed, amplitude, frequency
    pygame.init()
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)  # Set FULLSCREEN for fullscreen mode
    pygame.display.set_caption("Shattered Solitude")
    gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)

    glTranslatef(0.0, -3, -25)
    generate_landscape_once()
    # Export landscape to OBJ file
    export_to_obj('landscape.obj', landscape)
    print("Landscape exported successfully.")
    gravity = direction_down * 2  # Adjust the gravity strength

    global x_rotation, y_rotation, camera_position, amplitude, frequency, day, tick, skycolor, dusk  # Declare as global

    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL | pygame.RESIZABLE)  # Set FULLSCREEN for fullscreen mode
    gluPerspective(FOV, (display[0] / display[1]), 0.1, 50.0)

    # Set initial camera position
    camera_position = [0.0, -3, -25]

    speed = 1
    gravity = -0.5  # Adjust the gravity strength
    gravity_up = 0.5  # Adjust the gravity strength

    # Bobbing effect using landscape noise
    bob_offset = amplitude * noise(camera_position[0] / frequency, camera_position[2] / frequency)
    camera_position[1] = get_player_height() + bob_offset

    keys = pygame.key.get_pressed()
    cube()
    glClearColor(*skycolor, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_FOG)
    glFogfv(GL_FOG_COLOR, (*skycolor, 1.0))
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glEnable(GL_DEPTH_TEST)  # Enable depth testing
    if foggy == 3:
        glFogf(GL_FOG_START, 400)
        glFogf(GL_FOG_END, 1000)
        glEnable(GL_FOG)  # Enable fog if foggy is 3
    elif foggy == 2:
        glFogf(GL_FOG_START, 800)
        glFogf(GL_FOG_END, 1000)
        glEnable(GL_FOG)  # Enable fog if foggy is 2
    elif foggy == 1:
        glFogf(GL_FOG_START, 1000)
        glFogf(GL_FOG_END, 2000)
        glEnable(GL_FOG)  # Enable fog if foggy is 1
    elif foggy == 0:
        glDisable(GL_FOG)  # Disable fog if foggy is 0
    else:
        # Handle the case where foggy is neither 0, 1, nor 2
        print("Invalid value for foggy:", foggy)
    set_lighting()  # Enable lighting
    pygame.mouse.set_visible(False)  # Makes mouse invisible
    pygame.event.set_grab(True)  # Grabs the mouse input
    pygame.mouse.set_pos(display[0] // 2, display[1] // 2)  # Center the mouse cursor

    while True:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        screen_width, screen_height = display
        pygame.mouse.set_pos(screen_width // 2, screen_height // 2)
        clock.tick(target_fps)
        if speed > 1:
            speed = speed - 0.1
        pygame.mouse.set_visible(False)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    quit()

        keys = pygame.key.get_pressed()


        # Gravity simulation
        glTranslatef(0, -gravity, 0)

        intersection_point = ray_cast(camera_position, direction_down, max_distance)
        if intersection_point:
            glTranslatef(0, +gravity, 0)
            camera_position[1] = intersection_point[1] + player_height
        # Collision detection using ray tracing
        player_ray = [camera_position[0], camera_position[1], camera_position[2]]
        player_ray[1] -= player_height / 1  # Adjust the ray origin to be at the player's height

        for quad in landscape:
            v0, v1, v2, v3 = quad

            if (
                player_ray[0] > max(v0[0], v1[0], v2[0], v3[0]) or
                player_ray[0] < min(v0[0], v1[0], v2[0], v3[0]) or
                player_ray[2] > max(v0[2], v1[2], v2[2], v3[2]) or
                player_ray[2] < min(v0[2], v1[2], v2[2], v3[2])
            ):
                continue

            # Check if the player's height is below the terrain height
            terrain_height = max(v0[1], v1[1], v2[1], v3[1])
            if player_ray[1] < terrain_height:
                glTranslatef(0, +gravity, 0)
                # Adjust the world position based on proximity to the terrain
                camera_position[1] = terrain_height + player_height * -1
                break
            elif player_ray[1] > terrain_height:
                glTranslatef(0, -gravity, 0)
                # Adjust the world position based on proximity to the terrain
                camera_position[1] = terrain_height - player_height * 1
                break
        #Day/night
        if skycolor == day:
            dusk = 0
            if tick == -1:
                tickstop = True
            elif tick == 1:
                tickstop = False
            elif tick > 1:
                tickstop = False
            elif tick < -1:
                tickstop = True
            if tickstop == True:
                tick = tick + 0.001
            if tickstop == False:
                tick = tick - 0.001
            day = (0.01, tick/2, tick)  # Assign a value to day based on the condition
            skycolor = day
            glClearColor(*skycolor, 1.0)
            if foggy > 0:
                glFogfv(GL_FOG_COLOR, (*skycolor, 1.0))
        if skycolor == dusk:
            day = 0
            if tick == -1:
                tickstop = True
            elif tick == 1:
                tickstop = False
            elif tick > 1:
                tickstop = False
            elif tick < -1:
                tickstop = True
            if tickstop == True:
                tick = tick + 0.001
            if tickstop == False:
                tick = tick - 0.001
            dusk = (tick, tick/2, 0.01)  # Assign a value to dusk based on the condition
            skycolor = dusk
            glClearColor(*skycolor, 1.0)
            if foggy > 0:
                glFogfv(GL_FOG_COLOR, (*skycolor, 1.0))
        # Gravity simulation
        turnspeed = speed + 3
        glTranslatef(0, -gravity, 0)
        
        # Controls
        if keys[pygame.K_LSHIFT]:
            if speed < 3:
                speed = speed + 0.2
        if keys[pygame.K_w]:
            step_sound.play()
            camera_position[2] += speed * cos(radians(y_rotation))
            camera_position[0] -= speed * sin(radians(y_rotation))
        if keys[pygame.K_s]:
            step_sound.play()
            camera_position[2] -= speed * cos(radians(y_rotation))
            camera_position[0] += speed * sin(radians(y_rotation))
        if mousecontrol == False:
            if keys[pygame.K_a]:
                y_rotation -= turnspeed
            if keys[pygame.K_d]:
                y_rotation += turnspeed
        if mousecontrol == True:  # Only perform mouse control if enabled
            # Get the difference in mouse position from the center of the screen
            mouse_dx, mouse_dy = pygame.mouse.get_rel()
            # Update the camera rotation based on mouse movement
            y_rotation += mouse_dx / turnspeed
            # Optionally, you can adjust the sensitivity of mouse movement here
            if keys[pygame.K_a]:
                # Strafe left
                step_sound.play()
                camera_position[2] += speed * sin(radians(y_rotation))
                camera_position[0] += speed * cos(radians(y_rotation))
            if keys[pygame.K_d]:
                # Strafe right
                step_sound.play()
                camera_position[2] -= speed * sin(radians(y_rotation))
                camera_position[0] -= speed * cos(radians(y_rotation))
        # Wall Collision
        wall_collision()
        cube()

if __name__ == "__main__":
    main()