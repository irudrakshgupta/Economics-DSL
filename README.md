# 🏛️ EconomicsDSL

> **A Domain-Specific Language for Economic Modeling, Simulation, and Analysis**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-MVP-orange.svg)](README.md)

EconomicsDSL is a powerful, human-readable domain-specific language designed for economists, researchers, and analysts to build, simulate, and visualize complex economic models with minimal code. Built with Python, it combines the expressiveness of economic notation with the computational power of modern data science libraries.

## ✨ Key Features

### 🎯 **Declarative Modeling**
Write economic models in natural, mathematical syntax:
```eco
model IS_LM {
    // Parameters
    alpha = 0.3
    beta = 0.7
    
    // Equations
    Y = C + I + G
    C = alpha * Y
    I = beta * r^(-0.5)
}
```

### 📊 **Advanced Simulation**
- **Deterministic & Stochastic** simulation with built-in time axis
- **Time-series operators** for accessing historical values (`x[-1]`, `x[-2]`)
- **Monte Carlo** simulation capabilities
- **Policy shock** analysis with `shock()` function

### 📈 **Data Integration & Analysis**
- **Dataset import**: `import GDP from "data/gdp.csv"`
- **Econometric regression**: `regress(Y ~ X1 + X2, method="OLS")`
- **Statistical analysis** with built-in functions
- **External data** integration (IMF, World Bank APIs)

### 🎨 **Visualization & Reporting**
- **Automatic plotting**: `plot GDP vs time`
- **Multi-variable charts**: `plot [GDP, Consumption, Investment] vs time`
- **Professional reports**: `generate_report(format="pdf")`
- **Interactive dashboards** (planned)

### 🔬 **Advanced Economics**
- **Market equilibrium** solver: `equilibrium(market)`
- **Policy optimization**: `optimize_policy(target_fn, constraints)`
- **Game theory** support (Nash equilibrium, auctions)
- **Agent-based modeling** capabilities

### 🛡️ **Unit-Safe Computing**
Type-safe economic calculations with automatic unit checking:
```eco
GDP = 2000 * USD_BILLION
growth_rate = 3.5 * PERCENT
```

## 🚀 Quick Start

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/EconomicsDSL.git
cd EconomicsDSL
```

2. **Create virtual environment**:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Your First Model

Create a file called `my_model.eco`:

```eco
model SolowGrowth {
    // Model parameters
    A = 1.0          // Technology level
    alpha = 0.33     // Capital share
    savings_rate = 0.2
    depreciation = 0.05
    labor = 1.0
    capital = 1.0

    // Production function
    output = A * capital^alpha * labor^(1 - alpha)
    
    // Capital accumulation
    capital = capital + (savings_rate * output - depreciation * capital)

    // Simulation and analysis
    simulate over 50 years
    plot output vs time
    generate_report(format="pdf")
}
```

Run your model:
```bash
PYTHONPATH=src python -m eco.cli my_model.eco
```

## 📚 Language Reference

### Model Definition
```eco
model ModelName {
    // Variables and equations
}
```

### Variable Assignment
```eco
variable_name = expression
```

### Mathematical Expressions
```eco
// Basic arithmetic
result = a + b - c * d / e

// Powers
output = A * capital^alpha

// Functions
growth = log(GDP[-1] / GDP[-2])
```

### Time Series Operations
```eco
// Access previous values
lagged_value = variable[-1]    // Previous period
lagged_value = variable[-2]    // Two periods ago

// Moving averages
ma_5 = (variable + variable[-1] + variable[-2] + variable[-3] + variable[-4]) / 5
```

### Simulation Control
```eco
simulate over 100 years
simulate over 50 quarters
simulate over 12 months
```

### Data Import
```eco
import GDP from "data/gdp.csv"
import Inflation from "https://api.worldbank.org/data"
```

### Regression Analysis
```eco
results = regress(Y ~ X1 + X2 + X3, data=dataset, method="OLS")
```

### Visualization
```eco
plot GDP vs time
plot [GDP, Consumption, Investment] vs time
plot GDP vs Inflation
```

### Report Generation
```eco
generate_report(format="pdf")
generate_report(format="html")
```

## 🏗️ Architecture

```
EconomicsDSL/
├── src/eco/
│   ├── lexer.py          # Tokenizes source code
│   ├── parser.py         # Parses tokens into AST
│   ├── ast.py            # Abstract Syntax Tree definitions
│   ├── interpreter.py    # Executes models and simulations
│   ├── runtime/
│   │   ├── builtins.py   # Econometric functions
│   │   └── units.py      # Unit-safe computations
│   └── cli.py            # Command-line interface
├── examples/             # Example models
├── docs/                 # Documentation
└── tests/                # Test suite
```

## 📖 Examples

### Macroeconomic Models

#### IS-LM Model
```eco
model IS_LM {
    // Parameters
    alpha = 0.8
    beta = 0.1
    gamma = 0.2
    delta = 0.05
    
    // IS Curve
    Y = C + I + G
    C = alpha * Y
    I = beta - gamma * r
    G = 100
    
    // LM Curve
    M = 200
    P = 1
    L = delta * Y - 0.1 * r
    M/P = L
    
    simulate over 20 periods
    plot [Y, r] vs time
}
```

#### Phillips Curve
```eco
model PhillipsCurve {
    // Parameters
    alpha = 0.5
    beta = 0.3
    gamma = 0.1
    
    // Variables
    unemployment = 5.0
    inflation = 2.0
    expected_inflation = inflation[-1]
    
    // Phillips Curve
    inflation = expected_inflation - alpha * (unemployment - 5.0) + shock(0, 0.1)
    
    // Adaptive expectations
    expected_inflation = beta * inflation[-1] + (1 - beta) * expected_inflation[-1]
    
    simulate over 50 periods
    plot inflation vs unemployment
}
```

### Microeconomic Models

#### Supply and Demand
```eco
model MarketEquilibrium {
    // Demand function: Qd = a - b*P
    a = 100
    b = 2
    
    // Supply function: Qs = c + d*P
    c = 20
    d = 3
    
    // Market clearing
    Qd = a - b * P
    Qs = c + d * P
    Qd = Qs  // Equilibrium condition
    
    // Find equilibrium
    eq_result = equilibrium([P], Qd, Qs)
    P = eq_result.price
    Q = eq_result.quantity
    
    plot [Qd, Qs] vs P
}
```

### Econometric Analysis
```eco
model RegressionAnalysis {
    // Import data
    import data from "economic_data.csv"
    
    // Run regression
    results = regress(GDP ~ Investment + Labor + Technology, data=data, method="OLS")
    
    // Extract coefficients
    beta_inv = results.params["Investment"]
    beta_lab = results.params["Labor"]
    beta_tech = results.params["Technology"]
    
    // Generate report
    generate_report(format="pdf")
}
```

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Run specific example:
```bash
PYTHONPATH=src python -m eco.cli examples/SolowGrowth.eco
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
```bash
git clone https://github.com/yourusername/EconomicsDSL.git
cd EconomicsDSL
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Running Tests
```bash
pytest tests/
pytest tests/ --cov=src/eco
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Python](https://python.org)
- Visualization powered by [Matplotlib](https://matplotlib.org)
- Statistical analysis with [Statsmodels](https://www.statsmodels.org)
- Data manipulation with [Pandas](https://pandas.pydata.org)
- PDF generation with [ReportLab](https://www.reportlab.com)

## 📞 Support

- 📧 Email: support@economicsdsl.org
- 💬 Discussions: [GitHub Discussions](https://github.com/yourusername/EconomicsDSL/discussions)
- 🐛 Issues: [GitHub Issues](https://github.com/yourusername/EconomicsDSL/issues)
- 📖 Documentation: [docs.economicsdsl.org](https://docs.economicsdsl.org)

---

<div align="center">
  <strong>Built with ❤️ for the economics community</strong>
</div>