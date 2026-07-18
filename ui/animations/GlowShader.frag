// ZYRON/animations/GlowShader.frag
#version 150

// Fragment shader for creating real-time neon glow borders
// Samples source texture, calculates border margins, and blends glowing neon colors.

in vec2 qt_TexCoord0;
out vec4 fragColor;

uniform float qt_Opacity;
uniform sampler2D source;
uniform vec4 glowColor; // Passed from QML (e.g., cyan/pink)
uniform float glowStrength;

void main() {
    vec4 baseColor = texture(source, qt_TexCoord0);
    
    // Simplistic glow logic: increase intensity near transparency boundary borders
    float alpha = baseColor.a;
    float borderFactor = smoothstep(0.0, 0.1, alpha) * (1.0 - smoothstep(0.9, 1.0, alpha));
    
    vec4 neonGlow = glowColor * borderFactor * glowStrength;
    
    fragColor = (baseColor + neonGlow) * qt_Opacity;
}
