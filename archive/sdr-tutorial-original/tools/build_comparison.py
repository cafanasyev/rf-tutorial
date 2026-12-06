"""Builds data/sdr_comparison.csv and lessons/04-hardware-comparison.html from the ROWS below.

Edit ROWS (or replace it with a CSV loader), then run:  python3 tools/build_comparison.py
Prices were checked on 2 Dec 2026, without tax or shipping. EUR prices converted at 1.16 USD.
"""
import csv
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

COLUMNS = ["Model", "Type", "Price, USD ≈", "Bandwidth, MHz", "ADC bits", "Frequency range",
           "Transmit", "RX × TX", "Notes", "Price as listed", "Source", "Source URL"]

# model, type, price_usd, bandwidth_mhz, adc_bits (None = not published), freq_range,
# transmit, rx_tx, notes, price_as_listed, source_label, source_url
ROWS = [
    ("RTL-SDR Blog V3", "Receiver", 35, 2.4, 8, "24–1766 MHz (+0.5–28.8 MHz direct sampling)", "No", "1 × 0",
     "Cheapest decent starter. 1 ppm TCXO. HF through direct sampling is weak.", "$34.95–39.95, rtl-sdr.com",
     "rtl-sdr.com", "https://www.rtl-sdr.com/buy-rtl-sdr-dvb-t-dongles/"),
    ("RTL-SDR Blog V4L (Lite)", "Receiver", 38, 2.4, 8, "0.5–1766 MHz (HF via upconverter)", "No", "1 × 0",
     "Replaces the V4, which reached end of life in May 2026 (its tuner chip is gone). Limited run, needs the RTL-SDR Blog driver, less input filtering than the V4.",
     "$37.95, rtl-sdr.com", "rtl-sdr.com", "https://www.rtl-sdr.com/rtl-sdr-blog-v4-end-of-line/"),
    ("Airspy Mini", "Receiver", 99, 6, 12, "24–1700 MHz", "No", "1 × 0",
     "Compact step up from RTL-SDR for VHF/UHF.", "$99 list, Airspy",
     "rtl-sdr.com", "https://www.rtl-sdr.com/airspy-2026-summer-sale-20-off-all-airspy-products/"),
    ("SDRplay RSP1B", "Receiver", 133, 10, 14, "1 kHz–2 GHz", "No", "1 × 0",
     "Best budget all-rounder. 14 bits only up to about 6 MS/s, fewer at the full 10 MHz. AM/FM notch filters.",
     "$133 ex tax, SDRplay", "sdrplay.com", "https://sdrplay.com/rsp1b"),
    ("Airspy R2", "Receiver", 169, 10, 12, "24–1700 MHz", "No", "1 × 0",
     "Like the Mini, but 10 MHz wide.", "$169 list, Airspy",
     "rtl-sdr.com", "https://www.rtl-sdr.com/airspy-2026-summer-sale-20-off-all-airspy-products/"),
    ("Airspy HF+ Discovery", "Receiver", 169, 0.66, 18, "0.5 kHz–31 MHz, 60–260 MHz", "No", "1 × 0",
     "Best low-cost HF/VHF dynamic range (16+ effective bits), built-in preselectors. Narrow, no UHF.",
     "$169 list, Airspy", "rtl-sdr.com", "https://www.rtl-sdr.com/airspy-2026-summer-sale-20-off-all-airspy-products/"),
    ("Pluto+ (Chinese clone)", "Transceiver", 210, 56, 12, "70 MHz–6 GHz", "Full duplex", "2 × 2",
     "Unofficial Pluto derivative with Ethernet and 2×2. Quality varies by seller; 56 MHz and 6 GHz rely on an unofficial chip mode.",
     "~$180–250, eBay sellers", "ebay", "https://www.ebay.de/itm/256630697235"),
    ("ADALM-Pluto", "Transceiver", 230, 20, 12, "325 MHz–3.8 GHz (unlockable to 70 MHz–6 GHz)", "Full duplex", "1 × 1",
     "Analog Devices learning board. Little input filtering. 56 MHz only with an unofficial unlock.",
     "$229.86, DigiKey", "digikey.com", "https://www.digikey.com/en/videos/a/analog-devices/the-adalm-pluto"),
    ("SDRplay RSPdx-R2", "Receiver", 235, 10, 14, "1 kHz–2 GHz", "No", "1 × 0",
     "3 antenna inputs, better below 2 MHz (HDR mode). Strong pick for weak-signal listening.",
     "$235 ex tax, SDRplay", "sdrplay.com", "https://www.sdrplay.com/2024/05/10/"),
    ("SDRplay RSPduo", "Receiver", 279, 10, 14, "1 kHz–2 GHz", "No", "2 × 0",
     "Two tuners: 10 MHz on one, or about 2 MHz each on both at once.",
     "£214 ex VAT, SDRplay", "sdrplay.com", "https://www.sdrplay.com/rspduo/"),
    ("HackRF One", "Transceiver", 340, 20, 8, "1 MHz–6 GHz", "Half duplex", "1 × 1, not at once",
     "Being retired; major shops now sell the HackRF Pro instead. Many clones. Wide but rough receiver.",
     "$339.95 last retail, SparkFun", "sparkfun.com", "https://www.sparkfun.com/hackrf-one.html"),
    ("LimeSDR Mini 2.0", "Transceiver", 399, 30, 12, "10 MHz–3.5 GHz", "Full duplex", "1 × 1",
     "Open hardware. 30.72 MS/s (40 MHz RF filter). About $500 at distributors.",
     "$399, Crowd Supply", "crowdsupply.com", "https://crowdsupply.com/lime-micro/limesdr-mini-2"),
    ("HackRF Pro", "Transceiver", 400, 20, 8, "100 kHz–6 GHz", "Half duplex", "1 × 1, not at once",
     "HackRF One successor: TCXO, better RF. 16-bit mode only at low sample rates; 40 MS/s in 4-bit mode.",
     "$400, SparkFun", "sparkfun.com", "https://www.sparkfun.com/hackrf-pro.html"),
    ("bladeRF 2.0 micro xA4", "Transceiver", 540, 56, 12, "47 MHz–6 GHz (RX from 70 MHz)", "Full duplex", "2 × 2",
     "MIMO over USB 3.0. Small FPGA (49 kLE). Can lock to a 10 MHz reference.",
     "$540, Nuand", "nuand.com", "https://www.nuand.com/product-category/kits"),
    ("ANTSDR E200 (AD9361)", "Transceiver", 549, 56, 12, "70 MHz–6 GHz", "Full duplex", "2 × 2",
     "Gigabit Ethernet, Zynq FPGA, runs USRP (UHD) software. AD9363 version: $329, 325 MHz–3.8 GHz.",
     "$549 board, Crowd Supply", "crowdsupply.com", "https://www.crowdsupply.com/microphase-technology/antsdr-e200"),
    ("KrakenSDR", "Receiver", 750, 2.4, 8, "24–1766 MHz", "No", "5 × 0",
     "Five RTL-SDR channels on one clock: direction finding, passive radar.",
     "$750, rtl-sdr.com", "rtl-sdr.com", "https://www.rtl-sdr.com/buy-rtl-sdr-dvb-t-dongles/"),
    ("bladeRF 2.0 micro xA9", "Transceiver", 860, 56, 12, "47 MHz–6 GHz (RX from 70 MHz)", "Full duplex", "2 × 2",
     "Same radio as the xA4, much bigger FPGA (301 kLE) for on-board processing.",
     "$860, Nuand", "nuand.com", "https://nuand.com/shop"),
    ("Harogic SAN-60", "Spectrum analyzer", 2202, 50, None, "9 kHz–6 GHz", "No", "1 × 0",
     "Budget USB real-time analyzer. 100 MHz factory option. ADC bits not published.",
     "€1,898 ex VAT, eleshop.eu", "eleshop.eu", "https://eleshop.eu/harogic-san-60-usb-spectrum-analyser.html"),
    ("USRP B210", "Transceiver", 2387, 56, 12, "70 MHz–6 GHz", "Full duplex", "2 × 2",
     "Industry standard (UHD driver). Board only; GPSDO and case extra.",
     "$2,387, Ettus", "ettus.com", "https://www.ettus.com/all-products/UB210-KIT/"),
    ("Aaronia SPECTRAN V6 ECO 100XA-6", "Spectrum analyzer", 3284, 44, 16, "9 kHz–6 GHz (opt. 7.25 GHz)", "No", "1 × 0",
     "Entry Aaronia. RTSA-Suite PRO software; plugins for GNU Radio and SDR++.",
     "€2,830.95 ex VAT, The Debug Store", "thedebugstore.com", "https://thedebugstore.com/en-fi/collections/aaronia-ag-spectrum-analysers"),
    ("Aaronia SPECTRAN V6 PLUS 250XA-6", "Spectrum analyzer", 4595, 80, 16, "10 MHz–6 GHz (opt. 8 GHz)", "Option", "1 × 0 (TX option)",
     "120 MHz option. Distributor Meilhaus lists the PLUS series as end of life.",
     "€3,960.95 ex VAT, The Debug Store", "thedebugstore.com", "https://thedebugstore.com/en-lt/collections/aaronia-ag-spectrum-analysers"),
    ("Signal Hound BB60D", "Spectrum analyzer", 4950, 27, None, "9 kHz–6 GHz", "No", "1 × 0",
     "Preselector filters 130 MHz–6 GHz. Spike software. ADC bits not published.",
     "$4,950–5,450, Signal Hound", "signalhound.com", "https://signalhound.com/product-category/cal-cert-190"),
    ("Aaronia SPECTRAN V6 ECO 100XA-18", "Spectrum analyzer", 8731, 60, 16, "9 kHz–18 GHz", "No", "1 × 0",
     "Like the ECO 100XA-6, but up to 18 GHz.",
     "€7,526.95 ex VAT, The Debug Store", "thedebugstore.com", "https://thedebugstore.com/en-fi/collections/aaronia-ag-spectrum-analysers"),
    ("USRP X310", "Transceiver", 11462, 160, 14, "DC–6 GHz (set by daughterboards)", "Full duplex", "2 × 2",
     "Motherboard only: daughterboards cost extra. 10 GbE and PCIe.",
     "$11,462, NI", "ni.com", "https://www.ni.com/en/shop/hardware/software-defined-radios/model-usrp-x310"),
    ("Aaronia SPECTRAN V6 PLUS 2000XA-6", "Spectrum analyzer", 12512, 160, 16, "10 MHz–6 GHz (opt. 8 GHz)", "Yes (120 MHz)", "2 × 1",
     "245 MHz option. Analyzers with 160 MHz or more of real-time bandwidth face export restrictions. Meilhaus lists it as end of life.",
     "€10,785.95 ex VAT, The Debug Store", "thedebugstore.com", "https://thedebugstore.com/en-lt/collections/aaronia-ag-spectrum-analysers"),
    ("USRP X410", "Transceiver", 29950, 400, 12, "1 MHz–7.2 GHz", "Full duplex", "4 × 4",
     "GPS-disciplined OCXO included. Research-grade.",
     "$29,950, Ettus", "ettus.com", "https://ettus.com/products/usrp-x-series"),
]


def num(v):
    if v is None:
        return ""
    return f"{v:g}"


def write_csv():
    path = ROOT / "data" / "sdr_comparison.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in ROWS:
            w.writerow([r[0], r[1], r[2], num(r[3]), num(r[4]), r[5], r[6], r[7], r[8], r[9], r[10], r[11]])
    return path


def table_html():
    e = html.escape
    head = ("<tr><th class=\"sortable\" data-type=\"text\">Model</th>"
            "<th class=\"sortable\" data-type=\"text\">Type</th>"
            "<th class=\"sortable\" data-type=\"num\" aria-sort=\"ascending\">Price, USD ≈</th>"
            "<th class=\"sortable\" data-type=\"num\">Bandwidth, MHz</th>"
            "<th class=\"sortable\" data-type=\"num\">ADC bits</th>"
            "<th>Frequency range</th><th>Transmit</th><th>RX × TX</th>"
            "<th style=\"min-width:260px\">Notes</th><th>Price as listed</th><th>Source</th></tr>")
    body = []
    for r in ROWS:
        adc = "" if r[4] is None else num(r[4])
        body.append(
            "<tr>"
            f"<td><strong>{e(r[0])}</strong></td><td>{e(r[1])}</td>"
            f"<td class=\"num\" data-v=\"{r[2]}\">${r[2]:,}</td>"
            f"<td class=\"num\" data-v=\"{r[3]}\">{num(r[3])}</td>"
            f"<td class=\"num\" data-v=\"{'' if r[4] is None else r[4]}\">{adc or '—'}</td>"
            f"<td>{e(r[5])}</td><td>{e(r[6])}</td><td style=\"white-space:nowrap\">{e(r[7])}</td>"
            f"<td>{e(r[8])}</td><td>{e(r[9])}</td>"
            f"<td><a href=\"{e(r[11])}\">{e(r[10])}</a></td>"
            "</tr>")
    return f"<table id=\"sdr\"><thead>{head}</thead><tbody>\n" + "\n".join(body) + "\n</tbody></table>"


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>4. SDR hardware comparison</title>
<link rel="stylesheet" href="../assets/theme.css">
<style>.page {{ max-width: 1200px; }} .page .narrow {{ max-width: 760px; }}</style>
</head>
<body>
<main class="page">
<nav class="nav"><a href="03-direction-finding.html">← 3. Direction finding</a><a href="../index.html">All lessons →</a></nav>
<div class="narrow">
<h1>4. SDR hardware comparison</h1>
<p class="lede">26 SDRs and spectrum analyzers, from a $35 dongle to a $30,000 research radio. Tap a column name to sort.</p>
<p>Prices checked 2 Dec 2026, without tax or shipping. EUR prices converted at 1.16 USD. Bandwidth = widest slice of spectrum seen at once. ADC bits = native; real dynamic range is lower. <a href="../data/sdr_comparison.csv" download>Download as CSV</a>.</p>
</div>
<div class="table-wrap">
{table}
</div>
<div class="narrow">
<h2>What stands out</h2>
<ul>
<li><strong>RTL-SDR Blog V4 is no longer made.</strong> Production ended in May 2026 because its tuner chip is no longer produced. Buy the V4L or the V3 instead.</li>
<li><strong>HackRF One is being replaced.</strong> Shops now list it as retired and point buyers to the HackRF Pro ($400): better RF and a TCXO, but it still records 8-bit samples at 20 MS/s, and gets 16-bit only at low sample rates.</li>
<li><strong>Best value for weak signals below 2 GHz:</strong> SDRplay RSPdx-R2 ($235) or RSP1B ($133), both 14-bit. Choose the Airspy HF+ Discovery only if you stay below 260 MHz.</li>
<li><strong>For 2.4 or 5.8 GHz</strong> you need a 12-bit transceiver: bladeRF, ANTSDR E200 or USRP B210. They see 56 MHz at once but filter the input less than SDRplay or Airspy.</li>
<li><strong>Aaronia, Harogic and Signal Hound are spectrum analyzers, a different class.</strong> They are calibrated and real-time, filter the input well, and come with professional software, at about 10–50 times the price of a hobby SDR. The Harogic SAN-60 (about €1,900 before VAT) is the cheapest way in; for Aaronia, the ECO line is the current entry, and Meilhaus already lists the V6 PLUS series as end of life.</li>
<li><strong>Export rules:</strong> analyzers with 160 MHz or more of real-time bandwidth face export restrictions (see the 2000XA-6 row). This matters if the device has to cross a border.</li>
</ul>
<div class="sources">
<p>More sources for the notes above:</p>
<ul>
<li><a href="https://circuitdigest.com/news/the-30-sdr-is-disappearing-as-the-tv-tuner-chips-inside-rtl-sdr-dongles-go-end-of-life">The $30 SDR is disappearing — CircuitDigest</a></li>
<li><a href="https://core-electronics.com.au/great-scott-gadgets-hackrf-one-software-defined-radio.html">HackRF One, retired product — Core Electronics</a></li>
<li><a href="https://www.sparkfun.com/hackrf-pro.html">HackRF Pro — SparkFun</a></li>
<li><a href="https://meilhaus.com/en/products/spectran-v6-x">SPECTRAN V6 PLUS (EOL) — Meilhaus</a></li>
<li>Each table row links to where its price came from.</li>
</ul>
</div>
</div>
<nav class="nav" style="margin-top:32px"><a href="03-direction-finding.html">← 3. Direction finding</a><a href="../index.html">All lessons →</a></nav>
</main>
<script>
(function () {{
  var table = document.getElementById('sdr');
  var heads = table.querySelectorAll('th.sortable');
  heads.forEach(function (th) {{
    th.addEventListener('click', function () {{
      var idx = Array.prototype.indexOf.call(th.parentNode.children, th);
      var asc = th.getAttribute('aria-sort') !== 'ascending';
      heads.forEach(function (h) {{ h.removeAttribute('aria-sort'); }});
      th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
      var isNum = th.dataset.type === 'num';
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      rows.sort(function (a, b) {{
        var x = a.cells[idx], y = b.cells[idx];
        if (isNum) {{
          var xv = x.dataset.v === '' ? null : parseFloat(x.dataset.v);
          var yv = y.dataset.v === '' ? null : parseFloat(y.dataset.v);
          if (xv === null) return 1;
          if (yv === null) return -1;
          return asc ? xv - yv : yv - xv;
        }}
        return asc ? x.textContent.localeCompare(y.textContent) : y.textContent.localeCompare(x.textContent);
      }});
      rows.forEach(function (r) {{ table.tBodies[0].appendChild(r); }});
    }});
  }});
}})();
</script>
</body>
</html>
"""


def write_page():
    path = ROOT / "lessons" / "04-hardware-comparison.html"
    path.write_text(PAGE.format(table=table_html()), encoding="utf-8")
    return path


if __name__ == "__main__":
    print(write_csv())
    print(write_page())
