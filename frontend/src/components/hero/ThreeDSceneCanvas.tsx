import React, { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import * as THREE from 'three';

interface AnimatedCropFieldProps {
  paused: boolean;
}

const FarmLandscapeMesh: React.FC<AnimatedCropFieldProps> = ({ paused }) => {
  const groupRef = useRef<THREE.Group>(null);
  const sunRef = useRef<THREE.Mesh>(null);

  useFrame(({ clock }) => {
    if (paused) return;
    const t = clock.getElapsedTime();
    if (groupRef.current) {
      groupRef.current.rotation.y = Math.sin(t * 0.18) * 0.22;
    }
    if (sunRef.current) {
      sunRef.current.position.y = 2.6 + Math.sin(t * 0.5) * 0.12;
    }
  });

  // Generate terraced agricultural hills & crop stalks cleanly
  const cropRows = [-1.4, -0.7, 0, 0.7, 1.4];
  const cropCols = [-1.4, -0.7, 0, 0.7, 1.4];

  return (
    <>
      <ambientLight intensity={0.9} />
      <directionalLight position={[4, 6, 3]} intensity={1.35} color="#fde68a" />
      <pointLight position={[-3, 3, 2]} intensity={0.5} color="#34d399" />

      {/* Warm Sunlight Sphere */}
      <mesh ref={sunRef} position={[2.2, 2.6, -2.5]}>
        <sphereGeometry args={[0.55, 24, 24]} />
        <meshStandardMaterial color="#fbbf24" emissive="#f59e0b" emissiveIntensity={0.6} />
      </mesh>

      <group ref={groupRef} position={[0, -0.4, 0]}>
        {/* Fertile Soil Base */}
        <mesh position={[0, -0.35, 0]} receiveShadow>
          <cylinderGeometry args={[2.7, 3.0, 0.5, 32]} />
          <meshStandardMaterial color="#064e3b" roughness={0.85} />
        </mesh>

        {/* Emerald Terraced Crop Plateau */}
        <mesh position={[0, -0.05, 0]}>
          <cylinderGeometry args={[2.35, 2.5, 0.25, 32]} />
          <meshStandardMaterial color="#059669" roughness={0.7} />
        </mesh>

        {/* Stylized Crop Rows */}
        {cropRows.map((x) =>
          cropCols.map((z) => {
            if (Math.hypot(x, z) > 1.85) return null;
            return (
              <group key={`${x}-${z}`} position={[x, 0.15, z]}>
                <mesh position={[0, 0.25, 0]}>
                  <cylinderGeometry args={[0.04, 0.06, 0.5, 8]} />
                  <meshStandardMaterial color="#34d399" />
                </mesh>
                <mesh position={[0, 0.55, 0]}>
                  <sphereGeometry args={[0.11, 10, 10]} />
                  <meshStandardMaterial color="#f59e0b" roughness={0.4} />
                </mesh>
              </group>
            );
          })
        )}
      </group>
    </>
  );
};

export const ThreeDSceneCanvas: React.FC<{ paused: boolean }> = ({ paused }) => {
  return (
    <Canvas
      dpr={[1, 1.5]}
      camera={{ position: [0, 2.1, 4.8], fov: 42 }}
      gl={{ antialias: true, alpha: true, powerPreference: 'low-power' }}
      aria-hidden="true"
    >
      <FarmLandscapeMesh paused={paused} />
    </Canvas>
  );
};

export default ThreeDSceneCanvas;
