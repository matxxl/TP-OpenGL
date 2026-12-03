3D Graphics Rendering Concepts with Python & OpenGL

An educational project designed to explore and understand the fundamental pipeline of how 3D graphics are generated and rendered on a computer using Modern OpenGL and Python.

1) Project Overview

Modern 3D rendering relies on passing geometric data through a programmable GPU pipeline. This project implements a complete rendering loop from scratch without using high-level game engines, demonstrating how raw mathematical arrays become shaded, textured, and interactive 3D objects on a 2D screen.

2) Key 3D Rendering Concepts Covered

-The Graphics Pipeline & Shaders (GLSL): Writing and compiling custom Vertex Shaders (to handle geometry positioning) and Fragment Shaders (to compute pixel colors).

-GPU Memory Management: Using VAO (Vertex Array Objects), VBO (Vertex Buffer Objects), and EBO/IBO (Element/Index Buffer Objects) to store interleaved vertex data (positions, normals, RGB colors, and UV texture coordinates) directly in video memory without duplicating shared vertices.

-3D Transformations & Matrices: Applying linear algebra (pyrr) to manipulate objects in 3D space using Translation vectors, Rotation matrices (around X and Y axes), and Perspective Projection matrices (simulating depth and Field of View).

-Phong Lighting Model: Calculating realistic surface illumination in the fragment shader by combining Ambient, Diffuse, and Specular lighting components based on surface normals and light source direction.

-Texture Mapping: Loading an image (Image.webp) via Pillow, binding it as a 2D OpenGL texture, and mapping it onto 3D geometry using UV coordinates.

-Depth Testing (Z-Buffer): Enabling GL_DEPTH_TEST so the GPU properly resolves which surfaces are in front of others in 3D space.

3) Project Structure

-main.py — Initializes the GLFW window and OpenGL 3.3 Core context, loads buffers/textures, handles keyboard inputs, and runs the main render loop.

-phong.vert & phong.frag — The active shader pair implementing 3D matrix transformations, UV passing, and Phong lighting calculations.

-shader.vert & shader.frag — Minimalist baseline shaders mapping 3D coordinates directly to colors (useful for debugging geometry).

-requirements.txt — Python dependencies required to run the project.

-Image.webp — Texture file applied to the rendered 3D triangles (required at runtime).
