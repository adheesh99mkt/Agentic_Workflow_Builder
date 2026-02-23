import React from 'react';
import logo from "../../assets/SGS_AI_new.png"
import { motion, AnimatePresence } from "framer-motion";
import { useTheme } from '../../components/theme/ThemeProvider';

export function AuthLayout({ 
  children, 
  title, 
  subtitle,
  currentStep,
  totalSteps = 3
}: { 
  children: React.ReactNode, 
  title: string, 
  subtitle: string,
  currentStep?: number,
  totalSteps?: number
}) {
  useTheme(); // Used to ensure theme is loaded

  return (
    <div className="flex flex-col md:flex-row h-screen overflow-hidden bg-background relative">
      
      {/* Left Part - Animated Branding Section */}
      <motion.div 
        className="w-full md:w-1/2 h-1/3 md:h-full flex flex-col px-6 py-8 md:py-12 relative overflow-hidden"
        initial={{ opacity: 0, x: -50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
      >
        {/* Decorative Background Elements - Better positioning and visibility */}
        <div className="absolute inset-0 opacity-10 pointer-events-none">
          <motion.div 
            className="absolute top-1/4 left-1/4 w-40 h-40 bg-primary/20 rounded-full blur-3xl"
            animate={{ 
              scale: [1, 1.2, 1],
              rotate: [0, 10, 0]
            }}
            transition={{ 
              duration: 15,
              repeat: Infinity,
              repeatType: "reverse"
            }}
          />
          <motion.div 
            className="absolute bottom-1/4 right-1/4 w-36 h-36 bg-secondary/20 rounded-full blur-3xl"
            animate={{ 
              scale: [1, 1.3, 1],
              rotate: [0, -12, 0]
            }}
            transition={{ 
              duration: 18,
              repeat: Infinity,
              repeatType: "reverse",
              delay: 1
            }}
          />
        </div>

        {/* Content Container */}
        <div className="h-full flex-1 flex flex-col items-center justify-center text-left z-10 relative">
          {/* Logo with Enhanced Animation */}
          <motion.div 
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.7 }}
            className="space-y-2"
          >
            <div className="w-20 h-20 flex items-center justify-center bg-background/80 backdrop-blur-sm rounded-xl p-3 shadow-lg border border-border">
              <img src={logo} alt="SGS AI" className="max-h-full object-contain" />
            </div>
          </motion.div>

          {/* Title with Staggered Animation */}
          <motion.div 
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.7 }}
            className="space-y-2"
          >
            <motion.h1 
              className="text-2xl md:text-3xl font-bold tracking-tight text-foreground"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.5 }}
            >
              {title}
            </motion.h1>
            
            <motion.p 
              className="text-sm md:text-base font-light text-muted-foreground leading-relaxed max-w-md"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.7 }}
            >
              {subtitle}
            </motion.p>
          </motion.div>

          {/* Animated Progress Indicator for Onboarding Steps */}
          {currentStep !== undefined && (
            <motion.div 
              className="mt-6 flex items-center space-x-2"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 1 }}
            >
              <div className="flex space-x-1">
                {Array.from({ length: totalSteps }, (_, i) => i + 1).map((step) => (
                  <motion.div
                    key={step}
                    className="w-2 h-2 rounded-full bg-muted"
                    animate={{
                      backgroundColor: step <= currentStep ? "hsl(var(--primary))" : "hsl(var(--muted))",
                      scale: step === currentStep ? 1.2 : 1
                    }}
                    transition={{ duration: 0.3 }}
                  />
                ))}
              </div>
              <span className="text-xs text-muted-foreground font-medium">
                Step {currentStep} of {totalSteps}
              </span>
            </motion.div>
          )}
        </div>
      </motion.div>

      {/* Right Part - Split Card Layout */}
      <motion.div 
        className="w-full md:w-1/2 h-2/3 md:h-full overflow-y-auto px-6 py-8 flex flex-col custom-scroll relative"
        initial={{ opacity: 0, x: 50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.8, ease: "easeOut", delay: 0.2 }}
      >
        {/* Animated Background Elements - Better positioning and visibility */}
        <div className="absolute inset-0 opacity-5 pointer-events-none">
          <motion.div 
            className="absolute top-1/3 right-1/4 w-36 h-36 bg-gradient-to-br from-primary/10 to-secondary/10 rounded-full blur-3xl"
            animate={{ 
              scale: [1, 1.2, 1],
              rotate: [0, 10, 0]
            }}
            transition={{ 
              duration: 15,
              repeat: Infinity,
              repeatType: "reverse"
            }}
          />
          <motion.div 
            className="absolute bottom-1/3 left-1/4 w-32 h-32 bg-gradient-to-br from-secondary/10 to-accent/10 rounded-full blur-3xl"
            animate={{ 
              scale: [1, 1.3, 1],
              rotate: [0, -12, 0]
            }}
            transition={{ 
              duration: 18,
              repeat: Infinity,
              repeatType: "reverse",
              delay: 1
            }}
          />
        </div>

        {/* Header Section */}
        <motion.div 
          className="mb-6 text-center"
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
        >
          <motion.div 
            className="inline-flex items-center gap-2 px-3 py-1.5 bg-primary/5 rounded-full mb-3"
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.5 }}
          >
            <div className="w-1.5 h-1.5 bg-primary rounded-full animate-pulse"></div>
            <span className="text-xs font-medium text-primary">Secure Authentication</span>
          </motion.div>
          <h2 className="text-xl md:text-2xl font-bold text-foreground mb-2">{title}</h2>
          <p className="text-sm text-muted-foreground max-w-md mx-auto">{subtitle}</p>
        </motion.div>

        {/* Main Content Area - Split Card Approach */}
        <motion.div 
          className="flex-1 flex flex-col gap-4"
          layout
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <AnimatePresence mode="wait">
            <motion.div
              key={title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.4, ease: "easeInOut" }}
              className="flex flex-col gap-4"
            >
              {children}
            </motion.div>
          </AnimatePresence>
        </motion.div>

        {/* Footer */}
        <motion.div 
          className="mt-6 text-center"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
        >
          <div className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
            <div className="w-1.5 h-1.5 bg-success rounded-full animate-pulse"></div>
            <span>End-to-end encrypted</span>
            <div className="w-px h-2.5 bg-border"></div>
            <span>All rights reserved under SGS &copy; 2026</span>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}