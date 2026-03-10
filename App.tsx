import React, { useCallback } from 'react';
import { ReactFlow, Node, Edge, addEdge, useNodesState, useEdgesState, Controls, Background } from 'reactflow';
import 'reactflow/dist/style.css';
import { useSelector, useDispatch } from 'react-redux';
import { RootState, AppDispatch } from './store';
import { setSpeed, setPressure } from './store/slices/turbineSlice';

const initialNodes: Node[] = [
  { id: '1', type: 'default', position: { x: 100, y: 100 }, data: { label: 'Turbine' } },
  { id: '2', type: 'default', position: { x: 300, y: 100 }, data: { label: 'Element 1' } },
  { id: '3', type: 'default', position: { x: 500, y: 100 }, data: { label: 'SSE' } },
];

const initialEdges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2' },
  { id: 'e2-3', source: '2', target: '3' },
];

function App() {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const onConnect = useCallback((params: any) => setEdges((eds) => addEdge(params, eds)), [setEdges]);

  const dispatch = useDispatch<AppDispatch>();
  const { speed, pressure } = useSelector((state: RootState) => state.turbine);

  return (
    <div style={{ height: '100vh', display: 'flex' }}>
      <div style={{ width: '300px', padding: '20px', borderRight: '1px solid #ccc' }}>
        <h3>Control Panel</h3>
        <div>
          <label>Speed: {speed}</label>
          <input
            type="range"
            min="0"
            max="200"
            value={speed}
            onChange={(e) => dispatch(setSpeed(Number(e.target.value)))}
          />
        </div>
        <div>
          <label>Pressure: {pressure}</label>
          <input
            type="range"
            min="0"
            max="100"
            value={pressure}
            onChange={(e) => dispatch(setPressure(Number(e.target.value)))}
          />
        </div>
      </div>
      <div style={{ flex: 1 }}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          fitView
        >
          <Controls />
          <Background />
        </ReactFlow>
      </div>
    </div>
  );
}

export default App;
