#version 330 core

// Variable d'entrée, ici la position
layout (location = 0) in vec3 position;

// Déclaration de la variable uniforme
uniform vec4 translation;
uniform mat4 rotation;
uniform mat4 projection;

//Variable de sortie interpolée
out vec3 coordonnee_3d;

//Un Vertex Shader minimaliste
void main (void)
{
  //on sauvegarde la position initiale avant modification
  coordonnee_3d = position;

  //Coordonnees du sommet
  gl_Position = projection * ((rotation * vec4(position,1.0)) + translation);
  // gl_Position.x += 0.2; déplace le triangle sur la droite
}
