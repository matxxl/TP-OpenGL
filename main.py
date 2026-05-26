#!/usr/bin/env python3

import OpenGL.GL as GL
import glfw
import numpy as np
import os
import pyrr
from ctypes import *
from PIL import Image

def compile_shader(shader_content, shader_type):
    # compilation d'un shader donne selon son type ´
    shader_id = GL.glCreateShader(shader_type)
    GL.glShaderSource(shader_id, shader_content)
    GL.glCompileShader(shader_id)
    success = GL.glGetShaderiv(shader_id, GL.GL_COMPILE_STATUS)
    if not success:
        log = GL.glGetShaderInfoLog(shader_id).decode('ascii')
        print(f'{25*"-"}\nError compiling shader: \n\
            {shader_content}\n{5*"-"}\n{log}\n{25*"-"}')
    return shader_id

def create_program (vertex_source, fragment_source):
    #création d'un programme GPU
    vs_id = compile_shader (vertex_source, GL.GL_VERTEX_SHADER)
    fs_id = compile_shader (fragment_source, GL.GL_FRAGMENT_SHADER)
    if vs_id and fs_id:
        program_id = GL.glCreateProgram()
        GL.glAttachShader (program_id, vs_id)
        GL.glAttachShader (program_id, fs_id)
        GL.glLinkProgram (program_id)
        success = GL.glGetProgramiv (program_id, GL.GL_LINK_STATUS)
        if not success:
            log = GL.glGetProgramInfoLog (program_id).decode('ascii')
            print (f'{25*"-"}\nError linking program:\n{log}\n{25*"-"}')
        GL.glDeleteShader (vs_id)
        GL.glDeleteShader (fs_id)
    return program_id

def create_program_from_file(vs_file, fs_file):
    #création d'un programme GPU à partir de fichiers
    vs_content = open (vs_file, 'r').read() if os.path.exists(vs_file)\
        else print (f'{25*"-"}\nError reading file:\n{vs_file}\n{25*"-"}')
    fs_content = open(fs_file, 'r').read() if os.path.exists(fs_file)\
        else print (f'{25*"-"}\nError reading file:\n{fs_file}\n{25*"-"}')
    return create_program (vs_content, fs_content)

def load_texture(filename):
    if not os.path.exists(filename):
        print(f'{25*"-"}\nError reading file:\n{filename}\n{25*"-"}')
    im = Image.open(filename).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGBA')
    texture_id = GL.glGenTextures(1)
    # selection de la texture courante ´ a partir de son identifiant `
    GL.glBindTexture(GL.GL_TEXTURE_2D, texture_id)
    # parametrisation de la texture ´
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_REPEAT)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_REPEAT)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
    GL.glTexParameteri(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
    GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, im.width, im.height, 0, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, im.tobytes())
    return texture_id

class Game(object):
    """ fenêtre GLFW avec openGL """

    def __init__(self):
        self.window = self.init_window()
        self.init_context()
        self.init_programs()
        self.init_data()
        self.my_texture = load_texture("Image.webp")
        self.triangle_color = [1.0, 0.0, 0.0, 1.0]
        self.triangle_pos = [0.0, 0.0]
        self.angle_x = 0.0
        self.angle_y = 0.0
        self.triangle_pos = [0.0, 0.0, -5.0]  #projection : x = 0, y = 0, z = -5


    def init_window(self):
        # initialisation de la librairie glfw et du context opengl associé
        glfw.init()
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, GL.GL_TRUE)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        # création et parametrage de la fenêtre
        glfw.window_hint(glfw.RESIZABLE, False)
        window = glfw.create_window(800, 800, 'OpenGL', None, None)
        # parametrage de la fonction de gestion des évènements
        glfw.set_key_callback(window, self.key_callback)
        return window

    def init_context(self):
        # activation du context OpenGL pour la fenêtre
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        # activation de la gestion de la profondeur
        GL.glEnable(GL.GL_DEPTH_TEST)

    def init_programs(self):
        self.program_simple = create_program_from_file("shader.vert", "shader.frag")
        self.program_phong = create_program_from_file("phong.vert", "phong.frag")
        
    def init_data(self):
        # [ X,   Y,   Z,     NX,      NY,      NZ,     R,   G,   B,    U,   V  ]
        sommets = np.array((
        (0, 0, 0,0, 0, 1, 0, 0, 0, 0, 0),
        (1, 0, 0, -0.5774, -0.5774, -0.5774, 1, 0, 0, 1, 0),
        (0, 1, 0, -0.5774, -0.5774, -0.5774, 0, 1, 0, 0, 1),
        (0, 0, 1, -0.5, -0.5, 0.707, 1, 1, 0, 1, 1)), np.float32)
        index=np.array(((0, 1, 2), (0, 1, 3)), np.uint32)     # tableau d'indices permettant de ne pas dupliquer les sommets (0, 0, 0) et (1, 0, 0)
        # attribution d'une liste d'etat (1 indique la création d'une seule liste)
        vao = GL.glGenVertexArrays(1)
        # affectation de la liste d'etat courante ´
        GL.glBindVertexArray(vao)
        # attribution d’un buffer de donnees (1 indique la cr ´ eation d’un seul buffer) ´
        vbo = GL.glGenBuffers(1)
        # affectation du buffer courant
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo)
        # copie des donnees des sommets sur la carte graphique
        GL.glBufferData(GL.GL_ARRAY_BUFFER, sommets, GL.GL_STATIC_DRAW)
        # Les deux commandes suivantes sont stockees dans l' ´ etat du vao courant ´
        # Active l'utilisation des donnees de positions ´
        # (le 0 correspond a la location dans le vertex shader) `
        GL.glEnableVertexAttribArray(0)
        # Indique comment le buffer courant (dernier vbo "binde") ´
        # est utilise pour les positions des sommets ´
        sizefloat = sizeof(c_float())
        stride = 11 * sizefloat
        GL.glVertexAttribPointer(0, 3, GL.GL_FLOAT, GL.GL_FALSE, stride, None)  #pointeur de données pour la location 0
        GL.glEnableVertexAttribArray(1)
        GL.glVertexAttribPointer(1, 3, GL.GL_FLOAT, GL.GL_FALSE, stride, c_void_p(3 * sizefloat))  #pointeur de données pour la location 1
        GL.glEnableVertexAttribArray(2)
        GL.glVertexAttribPointer(2, 3, GL.GL_FLOAT, GL.GL_FALSE, stride, c_void_p(6 * sizefloat))
        GL.glEnableVertexAttribArray(3) #pour les dimensions du shader
        GL.glVertexAttribPointer(3, 3, GL.GL_FLOAT, GL.GL_FALSE, stride, c_void_p(9 * sizefloat))


        # attribution d’un autre buffer de donnees
        vboi = GL.glGenBuffers(1)
        # affectation du buffer courant (buffer d’indice)
        GL.glBindBuffer(GL.GL_ELEMENT_ARRAY_BUFFER,vboi)
        # copie des indices sur la carte graphique
        GL.glBufferData(GL.GL_ELEMENT_ARRAY_BUFFER,index,GL.GL_STATIC_DRAW)

    def run(self):
        # boucle d'affichage
        while not glfw.window_should_close(self.window):
            # choix de la couleur de fond
            t = glfw.get_time()
            #print(t) pour afficher les secondes, 164 fps
            GL.glClearColor(0.5, 0.2, 0.7, 1.0)
            # nettoyage de la fenêtre : fond et profondeur
            GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
            vitesse = 0.003
            if glfw.get_key(self.window, glfw.KEY_RIGHT) == glfw.PRESS:
                self.triangle_pos[0] += vitesse
            if glfw.get_key(self.window, glfw.KEY_LEFT) == glfw.PRESS:
                self.triangle_pos[0] -= vitesse
            if glfw.get_key(self.window, glfw.KEY_UP) == glfw.PRESS:
                self.triangle_pos[1] += vitesse
            if glfw.get_key(self.window, glfw.KEY_DOWN) == glfw.PRESS:
                self.triangle_pos[1] -= vitesse

            vr = 0.02 #vitesse de rotation
            #touches pour la rotation du triangle (i,j,k,l)
            if glfw.get_key(self.window, glfw.KEY_I) == glfw.PRESS:
                self.angle_x += vr
            if glfw.get_key(self.window, glfw.KEY_K) == glfw.PRESS:
                self.angle_x -= vr
            if glfw.get_key(self.window, glfw.KEY_J) == glfw.PRESS:
                self.angle_y += vr
            if glfw.get_key(self.window, glfw.KEY_L) == glfw.PRESS:
                self.angle_y -= vr

            #touches pour la profondeur
            if glfw.get_key(self.window, glfw.KEY_Y) == glfw.PRESS:
                self.triangle_pos[2] += vitesse
            if glfw.get_key(self.window, glfw.KEY_H) == glfw.PRESS:
                self.triangle_pos[2] -= vitesse

            rot_x_33 = pyrr.matrix33.create_from_x_rotation(self.angle_x)
            rot_y_33 = pyrr.matrix33.create_from_y_rotation(self.angle_y)
            # on multiplie les 2 rotations
            rotation_totale_33 = pyrr.matrix33.multiply(rot_x_33, rot_y_33)
            # on covertit la matrice de rotation en 4x4 homogène pour le shader vertex
            mat_rotation_44 = pyrr.matrix44.create_from_matrix33(rotation_totale_33)

            #matrice de projection : FOV de 50 deg, ratio de 1, distance entre 0.55 et 10
            mat_projection_44 = pyrr.matrix44.create_perspective_projection_matrix(50.0, 1.0, 0.5, 10.0)

            GL.glUseProgram(self.program_phong)
            # Recupère l'identifiant du programme courant 
            prog = GL.glGetIntegerv(GL.GL_CURRENT_PROGRAM)
            # Recupere l'identifiant de la variable translation dans le programme courant `
            loc = GL.glGetUniformLocation(prog, "translation")
            # Verifie que la variable existe 
            if loc == -1 :
                print("Pas de variable uniforme : translation")
            # change la valeur de la position à chaque pression de flèche
            GL.glUniform4f(loc, self.triangle_pos[0], self.triangle_pos[1], self.triangle_pos[2], 0.0)
            # --- Envoi de la couleur uniforme ---
            loc_color = GL.glGetUniformLocation(prog, "triangle_color")
            if loc_color != -1:
                GL.glUniform4f(loc_color, self.triangle_color[0], self.triangle_color[1], self.triangle_color[2], self.triangle_color[3])

            #envoi de la matrice de rotation aux shaders
            loc_rot = GL.glGetUniformLocation(prog, "rotation")
            if loc_rot != -1:
                GL.glUniformMatrix4fv(loc_rot, 1, GL.GL_FALSE, mat_rotation_44)

            loc_proj = GL.glGetUniformLocation(prog, "projection")
            if loc_proj != -1:
                GL.glUniformMatrix4fv(loc_proj, 1, GL.GL_FALSE, mat_projection_44)
            
            #ajout d'une texture au triangle
            GL.glBindTexture(GL.GL_TEXTURE_2D, self.my_texture)

            #on met ça avant l'affichage du triangle 
            GL.glDrawElements(GL.GL_TRIANGLES, 2*3, GL.GL_UNSIGNED_INT, None)   #on a changé glDrawArrays() par ça pour l'affichage de 2 triangles
            # changement de buffer d'affichage pour éviter un effet de scintillement
            glfw.swap_buffers(self.window)
            # gestion des évènements
            glfw.poll_events()
    
    def key_callback(self, win, key, scancode, action, mods):
        # sortie du programme si appui sur la touche 'echap'
        if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
            glfw.set_window_should_close(win, glfw.TRUE)
            # chgt couleur
        if action == glfw.PRESS:
            if key == glfw.KEY_R:
                self.triangle_color = [1.0, 0.0, 0.0, 1.0]  # Rouge
            elif key == glfw.KEY_G:
                self.triangle_color = [0.0, 1.0, 0.0, 1.0]  # Vert
            elif key == glfw.KEY_B:
                self.triangle_color = [0.0, 0.0, 1.0, 1.0]  # Bleu

def main():
    g = Game()
    g.run()
    glfw.terminate()

if __name__ == '__main__':
    main()