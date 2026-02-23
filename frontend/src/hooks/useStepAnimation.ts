import { useState, useEffect } from 'react';
import { useAnimation } from 'framer-motion';

interface StepAnimationConfig {
  totalSteps: number;
  currentStep: number;
  onComplete?: () => void;
}

export function useStepAnimation({ totalSteps, currentStep, onComplete }: StepAnimationConfig) {
  const [step, setStep] = useState(currentStep);
  const controls = useAnimation();

  useEffect(() => {
    if (currentStep !== step) {
      // Animate out
      controls.start({
        opacity: 0,
        x: currentStep > step ? 50 : -50,
        transition: { duration: 0.2 }
      }).then(() => {
        setStep(currentStep);
        // Animate in
        controls.start({
          opacity: 1,
          x: 0,
          transition: { duration: 0.3, delay: 0.1 }
        });
      });
    }
  }, [currentStep, step, controls]);

  useEffect(() => {
    if (currentStep === totalSteps && onComplete) {
      const timer = setTimeout(onComplete, 1000);
      return () => clearTimeout(timer);
    }
  }, [currentStep, totalSteps, onComplete]);

  return { controls, step };
}

// Predefined animation variants for common components
export const stepVariants = {
  enter: (direction: number) => ({
    x: direction > 0 ? 1000 : -1000,
    opacity: 0
  }),
  center: {
    zIndex: 1,
    x: 0,
    opacity: 1
  },
  exit: (direction: number) => ({
    zIndex: 0,
    x: direction < 0 ? 1000 : -1000,
    opacity: 0
  })
};

// Staggered animation for form elements
export const staggerContainer = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2
    }
  }
};

export const staggerItem = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 }
};

// Loading skeleton animations
export const skeletonVariants = {
  pulse: {
    opacity: [0.5, 1, 0.5],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      ease: "easeInOut"
    }
  }
};