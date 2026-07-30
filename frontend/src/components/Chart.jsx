import React, { useEffect, useRef } from 'react';

const Chart = ({ data, type = 'bar', width = 400, height = 300 }) => {
  const chartRef = useRef(null);

  useEffect(() => {
    if (!data || !data.length) return;

    const ctx = chartRef.current.getContext('2d');
    let chart;

    // Import Chart.js here to avoid SSR issues in Vite
    import('chart.js/auto').then(({ default: Chart }) => {
      chart = new Chart(ctx, {
        type,
        data: {
          labels: data.map(d => d.label || d.x || ''),
          datasets: [{
            label: 'Value',
            data: data.map(d => d.value || d.y || 0),
            backgroundColor: 'rgba(75, 192, 192, 0.2)',
            borderColor: 'rgba(75, 192, 192, 1)',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true
            }
          }
        }
      });
    }).catch(err => {
      console.error('Failed to load Chart.js:', err);
    });

    return () => chart?.destroy();
  }, [data, type, width, height]);

  return (
    <div style={{ width, height }}>
      <canvas ref={chartRef} />
    </div>
  );
};

export default Chart;

// Example usage:
// <Chart
//   data={[
//     { label: 'Type A', value: 10 },
//     { label: 'Type B', value: 15 },
//     { label: 'Type C', value: 7 }
//   ]}
//   type="bar"
// />
