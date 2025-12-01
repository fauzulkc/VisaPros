#!/bin/bash
# Script to start all country agent A2A servers

echo "Starting VisaPros Country Agent A2A Servers..."

# Start each server in the background
echo "Starting UK Agent on port 8001..."
uvicorn ukAgent.server:app --host localhost --port 8001 &

echo "Starting Canada Agent on port 8002..."
uvicorn canadaAgent.server:app --host localhost --port 8002 &

echo "Starting US Agent on port 8003..."
uvicorn usAgent.server:app --host localhost --port 8003 &

echo "Starting Australia Agent on port 8004..."
uvicorn australiaAgent.server:app --host localhost --port 8004 &

echo "Starting Norway Agent on port 8005..."
uvicorn norwayAgent.server:app --host localhost --port 8005 &

echo "Starting Germany Agent on port 8006..."
uvicorn germanyAgent.server:app --host localhost --port 8006 &

echo ""
echo "✅ All country agent servers started!"
echo ""
echo "Server URLs:"
echo "  UK:        http://localhost:8001"
echo "  Canada:    http://localhost:8002"
echo "  US:        http://localhost:8003"
echo "  Australia: http://localhost:8004"
echo "  Norway:    http://localhost:8005"
echo "  Germany:   http://localhost:8006"
echo ""
echo "To stop all servers, run: pkill -f 'uvicorn.*Agent.server'"
