import React from 'react';
import logo from "../../assets/SGS_AI_new.png"
import { motion } from "framer-motion";

export function AuthLayout({ children, title, subtitle }: { children: React.ReactNode, title: string, subtitle: string }) {
  return (
    <div className="flex flex-col md:flex-row h-screen overflow-hidden bg-primary relative">
      
      {/* Left Part */}
      <div className="w-full md:w-1/2 h-1/4 md:h-full flex flex-col px-12 py-12 relative overflow-hidden  md:flex">
        <div className="absolute inset-0 opacity-20 pointer-events-none">
          <div className="absolute -top-24 -left-24 w-96 h-96 bg-primary-foreground rounded-full opacity-5 blur-3xl" />
        </div>

        <div className="h-full flex-1 flex flex-row items-center text-left z-10 backdrop-blur-sm">
          <motion.div 
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.2, type: "spring" }}
            className="mr-3"
          >
            <div className="w-28 h-28 flex items-center justify-center">
              <img src={logo} alt="SGS AI" className="max-h-full object-contain" />
            </div>
          </motion.div>

          <motion.div 
            initial={{ x: -20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.8 }}
            className="max-w-sm space-y-2"
          >
            <h2 className="text-4xl font-semibold tracking-tight text-primary-foreground">
              {title}
            </h2>
            <p className="text-sm font-light text-primary-foreground/70 leading-relaxed">
              {subtitle}
            </p>
          </motion.div>
        </div>
      </div>

      {/* THE RIGID CENTER BUTTON */}
      {/* This sits exactly on the border between left and right */}
      

      {/* Right Part */}
      <motion.div 
        initial={{ x: 50, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        transition={{ duration: 0.6, ease: "anticipate" }}
        className="w-full md:w-1/2 h-full overflow-y-auto px-4 py-12 flex flex-col items-center justify-center custom-scroll"
      >
        <div className="w-full max-w-md space-y-3 z-10">
          <div className="bg-primary-foreground border border-primary/40 rounded-md p-10 shadow-md">
            {children}
          </div>
        </div>
        <div className="text-center text-[10px] uppercase tracking-widest text-primary-foreground/40 absolute bottom-4 w-full pointer-events-none">
        All rights reserved under SGS &copy; 2026 Agentic workflow builder.
      </div>
      </motion.div>

      {/* Footer */}
    </div>
  );
}