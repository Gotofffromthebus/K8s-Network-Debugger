import { create } from 'zustand';
import { NetworkTopology, NetworkNode, NetworkEdge } from '../types/network';

interface NetworkState {
  topology: NetworkTopology | null;
  isLoading: boolean;
  error: string | null;
  isConnected: boolean;
  fetchTopology: (namespace: string) => Promise<void>;
  analyzeNetwork: (namespace: string) => Promise<void>;
  clearError: () => void;
}

export const useNetworkStore = create<NetworkState>((set, get) => ({
  topology: null,
  isLoading: false,
  error: null,
  isConnected: true,

  fetchTopology: async (namespace: string) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await fetch(`/api/v1/visualization/topology/${namespace}`);
      
      if (!response.ok) {
        throw new Error(`Failed to fetch topology: ${response.statusText}`);
      }
      
      const topology = await response.json();
      set({ topology, isLoading: false });
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : 'Unknown error',
        isLoading: false 
      });
    }
  },

  analyzeNetwork: async (namespace: string) => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await fetch('/api/v1/analysis/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          namespace,
          include_services: true,
          include_policies: true,
          include_dns: true,
          timeout: 30
        })
      });
      
      if (!response.ok) {
        throw new Error(`Failed to start analysis: ${response.statusText}`);
      }
      
      const result = await response.json();
      set({ isLoading: false });
      
      // TODO: Poll for analysis completion
      return result;
    } catch (error) {
      set({ 
        error: error instanceof Error ? error.message : 'Unknown error',
        isLoading: false 
      });
    }
  },

  clearError: () => set({ error: null })
}));
