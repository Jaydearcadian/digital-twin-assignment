# Autonomous Monitor

An experiment in making smart contracts observe the internet using AI, without oracles.

## The Idea

Traditional smart contracts can't see the outside world. They need oracles - trusted middlemen to feed them data. This experiment explores a different approach: **what if smart contracts could directly access the internet and use AI to understand what they see?**

I built this to test if it's possible. Turns out it is, with some caveats.

## What It Does

The system monitors websites, extracts data using AI, and detects when thresholds are breached - all autonomously, no oracle required.

**Example**: Monitor Bitcoin's price and get alerted when it crosses $100k.

```python
# Create a monitor
create_monitor(
    name="Bitcoin $100k Alert",
    data_source="https://coinmarketcap.com/currencies/bitcoin/",
    metric_type="price",
    threshold_value="100000",
    condition="above",
    tolerance_percent="5.0"
)

# Check it (runs autonomously)
check_monitor(monitor_id=1)
# Returns: breach detected if BTC > $100k
```

The contract fetches the page, uses AI to extract the price, reaches consensus with validators, and records the result.

## How It Works

Four operations make this possible:

**1. Direct Web Access**
```python
web_data = gl.nondet.web.render(url, mode="text")
```
Contract fetches web pages directly.

**2. AI Extraction**
```python
result = gl.nondet.exec_prompt("Extract the price from this page...")
```
AI interprets unstructured data.

**3. Comparative Equivalence**
```python
def validator_fn(leaders_res):
    my_result = leader_fn()
    # Allow 5% variance
    return abs(my_result - leaders_res) <= tolerance
```
Validators don't need exact matches - prevents failures from dynamic data.

**4. Threshold Detection**
```python
if extracted_value > threshold:
    record_breach()
```

See [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) for technical details.

## What Actually Works

Based on weeks of testing:

**Works well (90%+ success)**:
- Price monitoring (crypto, stocks, commodities)
- Status page monitoring (uptime, service health)
- Numeric metrics (TVL, volume, counts)

**Works okay (70-85%)**:
- Weather/temperature data
- GitHub activity tracking
- Simple text extraction

**Doesn't work**:
- Paywalled content
- Heavy JavaScript sites
- Very generic "extract text" queries

The system achieved **95% success rate** for price monitoring after implementing comparative equivalence (allowing small variance between validators).

## Use Cases

**DeFi**: Monitor for exploit mentions on Twitter, trigger protocol pause

**DAOs**: Track if grant recipients are building (GitHub commits)

**Trading**: Multi-source price monitoring for arbitrage

**Infrastructure**: Monitor API status, switch to backup on failure

**Governance**: Verify claims in proposals against real data

More ideas in [docs/USE_CASES.md](docs/USE_CASES.md)

## Quick Start

**1. Deploy the contract**
```bash
# Copy contracts/SimpleMonitorV3.py
# Deploy to GenLayer Studio (localhost:8080)
# Save your contract address
```

**2. Run the frontend**
```bash
cd frontend
python -m http.server 3000
# Open http://localhost:3000
```

**3. Connect and create monitors**
- Enter your contract address
- Use quick templates or create custom monitors
- Check them manually or set up automation

Full guide: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

## Project Structure

```
contracts/
  SimpleMonitorV3.py          # Main contract (V3 with comparative equivalence)

frontend/
  index.html                  # Dashboard UI
  app.js                      # Monitor management
  styles.css                  # UI styling

docs/
  HOW_IT_WORKS.md            # Technical details
  USE_CASES.md               # Application ideas
  DEPLOYMENT.md              # Setup guide
  EXPERIMENT_NOTES.md        # What I learned building this
```

## Three-Layer Vision

This experiment focuses on **Layer 1: Monitoring** (observation).

The broader vision includes:
- **Layer 2: Coordination** - Correlate signals, filter false positives
- **Layer 3: Execution** - Safe autonomous actions

Layer 1 works. Layers 2-3 are experimental concepts for future work.

## Limitations

Being transparent about what this is and isn't:

**It's experimental**. 95% success rate for price monitoring is good, but not perfect.

**AI can hallucinate** (~3% of checks in my testing)

**Websites change**. Extraction can break if sites redesign.

**Gas costs matter**. Not suitable for high-frequency monitoring.

**Layer 1 only**. Coordination and execution layers are concepts, not built yet.

This is a proof of concept that the approach works, not a production-ready oracle replacement.

## Contributing & Using This

**This is an experiment shared openly**. You can:

### Use It
- **Fork it** - Take the code and build your own version
- **Modify it** - Change it for your needs
- **Learn from it** - See how it works, apply the concepts elsewhere
- **No permission needed** - MIT licensed

### Contr