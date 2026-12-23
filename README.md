![badge](https://img.shields.io/badge/python-3.13-orange.svg)
![badge](https://img.shields.io/badge/Panda3D-1.10.16-green.svg)


# skybox

This repository is intended as a learning project to experiment with different methods for creating custom skyboxes in 3D programming using panda3D. The four types of skyboxes I created use Cubemap, Spheremap, Display Region, and Shader, respectively. The texture images used for the Cubemap, Spheremap, and Display Region were generated from noise using the program in the following repository. All of them result in seamless, beautiful skies.

- [NoiseTexture](https://github.com/taKana671/NoiseTexture)
- [TextureGenerator](https://github.com/taKana671/TextureGenerator)  


# Requirements

* Panda3D 1.10.16
  
# Environment

* Python 3.13
* Windows11

# Skybox Demo

![Image](https://github.com/user-attachments/assets/5bbcfbf4-3a78-4595-ab43-272c6b400e9d)
<br>


### Clone this repository with submodule.

```
git clone --recursive https://github.com/taKana671/skybox.git
```

### Cubemap Skybox

A skybox using a cube map (6-sided texture).<br>
It renders sharply with absolutely no distortion, no matter which direction you look in (360 degrees).
<br>

Skybox image files created with [TextureGenerator](https://github.com/taKana671/TextureGenerator) must be renamed in advance.

<table>
    <tr>
      <th>before</th>
      <th>after</th>
    </tr>
    <tr>
      <th>img_front.png</th>
      <th>img_2.png</th>
    </tr>
    <tr>
      <th>img_right.png</th>
      <th>img_0.png</th>
    </tr>
    <tr>
      <th>img_back.png</th>
      <th>img_3.png</th>
    </tr>
    <tr>
      <th>img_left.png</th>
      <th>img_1.png</th>
    </tr>
    <tr>
      <th>img_top.png</th>
      <th>img_4.png</th>
    </tr>
    <tr>
      <th>img_bottom.png</th>
      <th>img_5.png</th>
    </tr>
</table>    
    
```
python skybox_demo_cubemap.py
```

### Display Region Skybox

A skybox that renders using a dedicated DisplayRegion separate from the camera.<br>
It is not affected by the main camera's far clip (rendering distance limit) or Z-buffer conflicts, ensuring the most stable performance even in vast fields. When discarding or switching, must call `remove_display_region` and restore the main camera's clear color.


```
python skybox_demo_displayregion.py
```

### Spheremap Skybox

A skybox using a sphere map (a single texture, such as an equidistant cylindrical projection).<br>
Since only a single texture image is required, it offers the simplest asset management and implementation. Texture distortion and seams are likely to appear near the zenith (directly above) and nadir (directly below).


```
python skybox_demo_spheremap.py
```

### Shader Skybox

A skybox created using procedural rendering with GLSL shaders.<br>
Requires no texture memory and exhibits absolutely no degradation due to resolution. Allows for the flexible incorporation of dynamic effects, such as moving clouds and changes in sky color over time. When using elapsed time (osg_FrameTime) in noise calculations, be mindful of floating-point precision issues.

```
python skybox_demo_shader.py
```

# Controls:
* Press [Esc] to quit.
* Press [up arrow] key to go foward.
* Press [left arrow] key to turn left.
* Press [right arrow] key to turn right.
* Press [down arrow] key to go back.


