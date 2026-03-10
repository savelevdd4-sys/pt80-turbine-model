import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface TurbineState {
  speed: number;
  pressure: number;
}

const initialState: TurbineState = {
  speed: 100,
  pressure: 50,
};

const turbineSlice = createSlice({
  name: 'turbine',
  initialState,
  reducers: {
    setSpeed: (state, action: PayloadAction<number>) => {
      state.speed = action.payload;
    },
    setPressure: (state, action: PayloadAction<number>) => {
      state.pressure = action.payload;
    },
  },
});

export const { setSpeed, setPressure } = turbineSlice.actions;
export default turbineSlice.reducer;