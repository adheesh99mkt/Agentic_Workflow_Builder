/* eslint-disable @typescript-eslint/no-unused-vars */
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
    <div className="flex flex-col md:flex-row h-screen overflow-hidden bg-background relative ">

      {/* Left Part — Muted panel (matches Keycloak ai-platform-theme) */}
      <motion.div
        className="w-full md:w-1/2 h-1/5 md:h-[100%] flex flex-col items-center justify-center px-6 py-8 md:py-12 relative overflow-hidden bg-muted"
        initial={{ opacity: 0, x: -50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
      >
        {/* Decorative blobs — 50% opacity, mirrors Keycloak template */}
        <div className="absolute inset-0 opacity-50 pointer-events-none">
          <motion.div
            className="absolute top-1/4 left-1/4 w-40 h-40 rounded-full blur-3xl"
            style={{ backgroundColor: "hsl(var(--primary) / 0.2)" }}
            animate={{ scale: [1, 1.2, 1], rotate: [0, 10, 0] }}
            transition={{ duration: 15, repeat: Infinity, repeatType: "reverse" }}
          />
          <motion.div
            className="absolute bottom-1/4 right-1/4 w-36 h-36 rounded-full blur-3xl"
            style={{ backgroundColor: "hsl(var(--secondary) / 0.4)" }}
            animate={{ scale: [1, 1.3, 1], rotate: [0, -12, 0] }}
            transition={{ duration: 18, repeat: Infinity, repeatType: "reverse", delay: 1 }}
          />
        </div>

        {/* Thin right-edge divider */}
        <div className="absolute right-0 top-0 bottom-0 w-px bg-border" />

        {/* Content */}
        <div className="h-full flex-1 flex flex-col items-center justify-center z-10 relative">
          <motion.div
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.7 }}
          >
            <div className="md:w-28 md:h-28 h-1/5 w-1/5 flex md:items-center md:justify-center bg-transparent rounded-full p-1 mb-2 md:p-3 md:mb-4">
              <img src={logo} alt="SGS AI" className="max-h-full object-contain" />
            </div>
          </motion.div>

          <motion.div
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            transition={{ delay: 0.4, duration: 0.7 }}
            className="space-y-2 text-center"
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
              className="text-sm md:text-base font-light leading-relaxed max-w-xs text-muted-foreground"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.7 }}
            >
              {subtitle}
            </motion.p>
          </motion.div>

          {/* Step dots */}
          <motion.div
            className="mt-8 flex items-center gap-2"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 1 }}
          >
            <div className="flex gap-1.5">
              {[1, 2, 3].map((step) => (
                <motion.div
                  key={step}
                  className="h-1.5 rounded-full"
                  animate={{
                    backgroundColor: step === currentStep || step === 1
                      ? "hsl(var(--primary))"
                      : "hsl(var(--primary) / 0.25)",
                    width: step === currentStep ? "20px" : "6px",
                  }}
                  transition={{ duration: 0.35 }}
                />
              ))}
            </div>
            <span className="text-[11px] font-medium text-muted-foreground/60">
              {`Step ${currentStep || 1} of ${totalSteps || 3}`}
            </span>
          </motion.div>
        </div>
      </motion.div>

      {/* Right Part — Clean white form panel */}
      <motion.div
        className="w-full md:w-1/2 h-2/3 md:h-full overflow-y-auto custom-scroll relative bg-background"
        initial={{ opacity: 0, x: 50 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.8, ease: "easeOut", delay: 0.2 }}
      >
        {/* Very faint brand tint blobs — 20% opacity, mirrors Keycloak right panel */}
        <div className="absolute inset-0 pointer-events-none overflow-hidden" style={{ opacity: 0.2 }}>
          <div className="absolute top-1/3 right-1/4 w-36 h-36 rounded-full blur-3xl"
               style={{ background: "linear-gradient(135deg, hsl(var(--primary) / 0.15), hsl(var(--secondary) / 0.15))" }} />
          <div className="absolute bottom-1/3 left-1/4 w-32 h-32 rounded-full blur-3xl"
               style={{ background: "linear-gradient(135deg, hsl(var(--secondary) / 0.15), hsl(var(--accent) / 0.15))" }} />
        </div>

        {/* Vertical centering wrapper */}
        <div className="min-h-full flex flex-col justify-center items-center px-6 py-8 relative z-10">

          {/* Badge */}
          <motion.div
            className="mb-6 text-center"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
          >
            <motion.div
              className="inline-flex items-center gap-2 px-3 py-1 rounded-full"
              style={{ backgroundColor: "hsl(var(--primary) / 0.08)" }}
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ delay: 0.5 }}
            >
              <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: "hsl(var(--primary))" }} />
              <span className="text-xs font-medium" style={{ color: "hsl(var(--primary))" }}>Secure Authentication</span>
            </motion.div>
          </motion.div>

          {/* Main Content */}
          <motion.div
            className="w-full flex flex-col gap-2"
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
            className="mt-8 text-center"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.8 }}
          >
            <div className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
              <div className="w-1.5 h-1.5 rounded-full animate-pulse" style={{ backgroundColor: "hsl(var(--success))" }} />
              <span>End-to-end encrypted</span>
              <div className="w-px h-2.5 bg-border" />
              <span>All rights reserved under SGS &copy; 2026</span>
            </div>
          </motion.div>

        </div>
      </motion.div>
    </div>
  );
}
