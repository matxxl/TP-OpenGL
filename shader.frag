#version 330 core

// Variable de sortie (sera utilisé comme couleur)
out vec4 color;
uniform vec4 triangle_color;
in vec3 coordonnee_3d;

//Un Fragment Shader minimaliste
void main (void)
{
  //Couleur du fragment (coordonnées comme couleurs)
  color = vec4(coordonnee_3d.x, coordonnee_3d.y, coordonnee_3d.z, 1.0);
}
