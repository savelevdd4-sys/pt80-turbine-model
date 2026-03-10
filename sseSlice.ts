import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface SseState {
  connected: boolean;
  messages: string[];
}

const initialState: SseState = {
  connected: false,
  messages: [],
};

const sseSlice = createSlice({
  name: 'sse',
  initialState,
  reducers: {
    setConnected: (state, action: PayloadAction<boolean>) => {
      state.connected = action.payload;
    },
    addMessage: (state, action: PayloadAction<string>) => {
      state.messages.push(action.payload);
    },
  },
});

export const { setConnected, addMessage } = sseSlice.actions;
export default sseSlice.reducer;