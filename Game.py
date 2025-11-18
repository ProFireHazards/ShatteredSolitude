import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import pygame.mixer
import numpy as np

# Remove landscape generation related code

def load_obj(filename):
    vertices = []
    faces = []
    with open(filename, 'r') as file:
        for line in file:
            if line.startswith('v '):
                vertices.append(list(map(float, line.strip().split()[1:])))
            elif line.startswith('f '):
                face = [int(vertex.split('/')[0]) - 1 for vertex in line.strip().split()[1:]]
                faces.append(face)
    return vertices, faces

def draw_landscape(vertices, faces):
    glBegin(GL_TRIANGLES)
    for face in faces:
        for vertex_index in face:
            glVertex3fv(vertices[vertex_index])
    glEnd()

def main():
    pygame.init()
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Shattered Solitude")
    gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
    glTranslatef(0.0, -3, -25)

    vertices, faces = load_obj('landscape.obj')

    camera_position = [0.0, -3, -25]
    speed = 2

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            camera_position[2] += speed
        if keys[pygame.K_s]:
            camera_position[2] -= speed
        if keys[pygame.K_a]:
            camera_position[0] += speed
        if keys[pygame.K_d]:
            camera_position[0] -= speed

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        glPushMatrix()
        glTranslatef(*camera_position)
        draw_landscape(vertices, faces)
        glPopMatrix()
        pygame.display.flip()

if __name__ == "__main__":
    main()
