#version 430

in vec3 vtx_dir;
uniform vec3 sun_direction;
uniform float osg_FrameTime; 
out vec4 p3d_FragColor;

float hash(vec2 p) {
    vec3 p3  = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    mat2 rot = mat2(cos(0.5), sin(0.5), -sin(0.5), cos(0.5));
    for (int i = 0; i < 4; ++i) {
        v += a * noise(p);
        p = rot * p * 2.0 + vec2(100.0);
        a *= 0.5;
    }
    return v;
}

void main() {
    vec3 dir = normalize(vtx_dir);
    
    vec3 sky_top = vec3(0.05, 0.40, 0.85);
    vec3 sky_horizon = vec3(0.65, 0.82, 0.95);

    float h = max(dir.z, 0.0);
    vec3 sky_color = mix(sky_horizon, sky_top, pow(h, 0.75));
    
    if (dir.z > 0.0) {
        vec2 cloud_uv = dir.xy / (dir.z + 0.15) * 1.2;
        
        // Limit the cycle in the mod so that the values don't become excessively large over time.
        float t = mod(osg_FrameTime, 10000.0);
        cloud_uv += vec2(t * 0.02, t * 0.01);
        
        float n = fbm(cloud_uv);
        
        float cloud_density = smoothstep(0.45, 0.75, n);
        cloud_density *= smoothstep(0.0, 0.25, dir.z);
        
        float sun_dot = max(dot(dir, normalize(sun_direction)), 0.0);
        vec3 cloud_base = vec3(0.92, 0.94, 0.98);
        vec3 cloud_lit = vec3(1.0, 0.98, 0.92);
        vec3 cloud_color = mix(cloud_base, cloud_lit, pow(sun_dot, 4.0));
        
        sky_color = mix(sky_color, cloud_color, cloud_density * 0.9);
    }

    float sun_glow = max(dot(dir, normalize(sun_direction)), 0.0);
    sky_color += vec3(1.0, 1.0, 0.95) * pow(sun_glow, 128.0); 
    sky_color += vec3(0.3, 0.4, 0.4) * pow(sun_glow, 8.0);  
    
    p3d_FragColor = vec4(sky_color, 1.0);
}