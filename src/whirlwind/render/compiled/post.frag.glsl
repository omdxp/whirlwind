#version 330

uniform sampler2D scene;

layout(location = 0) out vec4 frag;
in vec2 v_uv;

void main()
{
    frag = texture(scene, v_uv);
}

