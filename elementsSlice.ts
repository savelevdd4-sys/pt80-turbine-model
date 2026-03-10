import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Element {
  id: string;
  name: string;
  status: 'active' | 'inactive';
  parameters: { temp: number; pressure: number };
}

interface ElementsState {
  items: Element[];
}

const initialState: ElementsState = {
  items: [
    { id: '1', name: 'Element 1', status: 'active', parameters: { temp: 25, pressure: 1.0 } },
    { id: '2', name: 'Element 2', status: 'inactive', parameters: { temp: 20, pressure: 0.8 } },
  ],
};

const elementsSlice = createSlice({
  name: 'elements',
  initialState,
  reducers: {
    addElement: (state, action: PayloadAction<Element>) => {
      state.items.push(action.payload);
    },
    removeElement: (state, action: PayloadAction<string>) => {
      state.items = state.items.filter(item => item.id !== action.payload);
    },
    updateStatus: (state, action: PayloadAction<{ id: string; status: 'active' | 'inactive' }>) => {
      const element = state.items.find(item => item.id === action.payload.id);
      if (element) {
        element.status = action.payload.status;
      }
    },
    updateParameters: (state, action: PayloadAction<{ id: string; parameters: { temp: number; pressure: number } }>) => {
      const element = state.items.find(item => item.id === action.payload.id);
      if (element) {
        element.parameters = action.payload.parameters;
      }
    },
  },
});

export const { addElement, removeElement, updateStatus, updateParameters } = elementsSlice.actions;
export default elementsSlice.reducer;