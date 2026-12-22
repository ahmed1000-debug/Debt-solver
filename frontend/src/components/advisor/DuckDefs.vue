<script setup lang="ts"></script>

<!-- Gradients and clips shared by every DuckMascot on the page; rendered once. -->
<template>
  <svg width="0" height="0" class="pointer-events-none absolute" aria-hidden="true" focusable="false">
    <defs>
<linearGradient id="gold-grad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#f6d365" />
              <stop offset="35%" stop-color="#d4a03a" />
              <stop offset="70%" stop-color="#f3ca65" />
              <stop offset="100%" stop-color="#a8761f" />
            </linearGradient>
<linearGradient id="hat-band-grad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#b58328" />
              <stop offset="40%" stop-color="#f6d365" />
              <stop offset="68%" stop-color="#d4a03a" />
              <stop offset="100%" stop-color="#8c6218" />
            </linearGradient>
<linearGradient id="bill-grad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#ffcf54" />
              <stop offset="55%" stop-color="#f7b733" />
              <stop offset="100%" stop-color="#e08200" />
            </linearGradient>
<linearGradient id="hat-navy-grad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#0d1b2a" />
              <stop offset="30%" stop-color="#1d3247" />
              <stop offset="55%" stop-color="#0d1b2a" />
              <stop offset="100%" stop-color="#09131e" />
            </linearGradient>
<linearGradient id="sheen-grad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#ffffff" stop-opacity="0" />
              <stop offset="50%" stop-color="#ffffff" stop-opacity="0.78" />
              <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
            </linearGradient>
<linearGradient id="scan-trail-grad" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#f3ca65" stop-opacity="0" />
              <stop offset="100%" stop-color="#f3ca65" stop-opacity="0.45" />
            </linearGradient>
<filter id="gold-glow" x="-40%" y="-40%" width="180%" height="180%">
              <feGaussianBlur stdDeviation="3.2" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
<clipPath id="duck-clip"><circle r="83.26" /></clipPath>
<clipPath id="lens-left-clip"><ellipse cx="-2" cy="18" rx="13" ry="15" /></clipPath>
<clipPath id="lens-right-clip"><ellipse cx="30" cy="15" rx="10.5" ry="12.5" /></clipPath>
    </defs>
  </svg>
</template>
