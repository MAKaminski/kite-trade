#!/bin/bash
# Convenience script to activate Python 3.10 virtual environment
echo "Activating Python 3.10 virtual environment..."
source venv_py310/bin/activate
echo "Python version: $(python --version)"
echo "Virtual environment activated!"
echo ""
echo "To deactivate, run: deactivate"
echo "To run your project: python src/main.py"
