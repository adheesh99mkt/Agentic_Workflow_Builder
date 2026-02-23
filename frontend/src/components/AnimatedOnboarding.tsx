import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '../components/ui/button';
import { useStepAnimation, stepVariants, staggerContainer, staggerItem } from '../hooks/useStepAnimation';
import { ChevronLeft, ChevronRight, Check, User, Building, Settings } from 'lucide-react';

const ONBOARDING_STEPS = [
  {
    id: 1,
    title: "Welcome to SGS AI",
    subtitle: "Let's get you started with your AI workflow platform",
    icon: User,
    content: () => (
      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        className="space-y-6"
      >
        <motion.div variants={staggerItem} className="text-center">
          <h3 className="text-2xl font-bold text-primary">Personal Information</h3>
          <p className="text-muted-foreground mt-2">Tell us about yourself to personalize your experience</p>
        </motion.div>
        
        <motion.div variants={staggerItem} className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Full Name</label>
            <input 
              type="text" 
              className="w-full px-4 py-3 border border-input rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="Enter your full name"
            />
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium">Email Address</label>
            <input 
              type="email" 
              className="w-full px-4 py-3 border border-input rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="your.email@example.com"
            />
          </div>
        </motion.div>
      </motion.div>
    )
  },
  {
    id: 2,
    title: "Company Setup",
    subtitle: "Configure your organization's workspace",
    icon: Building,
    content: () => (
      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        className="space-y-6"
      >
        <motion.div variants={staggerItem} className="text-center">
          <h3 className="text-2xl font-bold text-primary">Organization Details</h3>
          <p className="text-muted-foreground mt-2">Set up your company workspace and team access</p>
        </motion.div>
        
        <motion.div variants={staggerItem} className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Company Name</label>
            <input 
              type="text" 
              className="w-full px-4 py-3 border border-input rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="Your company name"
            />
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium">Industry</label>
            <select className="w-full px-4 py-3 border border-input rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent">
              <option value="">Select your industry</option>
              <option value="technology">Technology</option>
              <option value="finance">Finance</option>
              <option value="healthcare">Healthcare</option>
              <option value="manufacturing">Manufacturing</option>
            </select>
          </div>
        </motion.div>
      </motion.div>
    )
  },
  {
    id: 3,
    title: "Preferences",
    subtitle: "Customize your AI workflow experience",
    icon: Settings,
    content: () => (
      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        className="space-y-6"
      >
        <motion.div variants={staggerItem} className="text-center">
          <h3 className="text-2xl font-bold text-primary">Setup Preferences</h3>
          <p className="text-muted-foreground mt-2">Choose your preferred settings and notifications</p>
        </motion.div>
        
        <motion.div variants={staggerItem} className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-muted rounded-lg">
            <div>
              <h4 className="font-medium">Email Notifications</h4>
              <p className="text-sm text-muted-foreground">Receive updates about your workflows</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" defaultChecked />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/30 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
            </label>
          </div>
          
          <div className="flex items-center justify-between p-4 bg-muted rounded-lg">
            <div>
              <h4 className="font-medium">Dark Mode</h4>
              <p className="text-sm text-muted-foreground">Enable dark theme for better visibility</p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input type="checkbox" className="sr-only peer" />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/30 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
            </label>
          </div>
        </motion.div>
      </motion.div>
    )
  }
];

export function AnimatedOnboarding() {
  const [currentStep, setCurrentStep] = useState(1);
  const [direction, setDirection] = useState(0);
  
  useStepAnimation({
    totalSteps: ONBOARDING_STEPS.length,
    currentStep,
    onComplete: () => {
      // Handle onboarding completion
      console.log('Onboarding completed!');
    }
  });

  const nextStep = () => {
    if (currentStep < ONBOARDING_STEPS.length) {
      setDirection(1);
      setCurrentStep(prev => prev + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 1) {
      setDirection(-1);
      setCurrentStep(prev => prev - 1);
    }
  };

  const currentStepData = ONBOARDING_STEPS.find(step => step.id === currentStep);
  const IconComponent = currentStepData?.icon;

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary to-primary/90 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl bg-white rounded-2xl shadow-2xl overflow-hidden">
        {/* Progress Header */}
        <div className="p-6 border-b">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-2xl font-bold text-primary">Getting Started</h1>
            <div className="flex items-center space-x-2">
              {ONBOARDING_STEPS.map((step) => (
                <motion.div
                  key={step.id}
                  className={`w-3 h-3 rounded-full ${
                    step.id <= currentStep 
                      ? 'bg-primary' 
                      : 'bg-gray-200'
                  }`}
                  animate={{ 
                    scale: step.id === currentStep ? 1.2 : 1,
                    backgroundColor: step.id <= currentStep 
                      ? 'hsl(var(--primary))' 
                      : 'hsl(var(--muted))'
                  }}
                  transition={{ duration: 0.3 }}
                />
              ))}
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            {IconComponent && <IconComponent className="w-6 h-6 text-primary" />}
            <div>
              <h2 className="font-semibold text-primary">{currentStepData?.title}</h2>
              <p className="text-sm text-muted-foreground">{currentStepData?.subtitle}</p>
            </div>
          </div>
        </div>

        {/* Content Area */}
        <div className="p-8">
          <AnimatePresence mode="wait" custom={direction}>
            <motion.div
              key={currentStep}
              custom={direction}
              variants={stepVariants}
              initial="enter"
              animate="center"
              exit="exit"
              transition={{
                x: { type: "spring", stiffness: 300, damping: 30 },
                opacity: { duration: 0.2 }
              }}
              className="min-h-[400px]"
            >
              {currentStepData?.content()}
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Navigation */}
        <div className="p-6 border-t bg-gray-50 flex justify-between">
          <Button
            variant="outline"
            onClick={prevStep}
            disabled={currentStep === 1}
            className="flex items-center space-x-2"
          >
            <ChevronLeft className="w-4 h-4" />
            <span>Previous</span>
          </Button>
          
          <div className="flex items-center space-x-3">
            <span className="text-sm text-muted-foreground">
              Step {currentStep} of {ONBOARDING_STEPS.length}
            </span>
            {currentStep === ONBOARDING_STEPS.length ? (
              <Button className="flex items-center space-x-2 bg-green-600 hover:bg-green-700">
                <Check className="w-4 h-4" />
                <span>Complete Setup</span>
              </Button>
            ) : (
              <Button 
                onClick={nextStep}
                className="flex items-center space-x-2"
              >
                <span>Next</span>
                <ChevronRight className="w-4 h-4" />
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}