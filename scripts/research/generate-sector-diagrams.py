"""Generate text-first explanatory diagrams, using only the standard library."""
from html import escape
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parents[2]


def flow(slug, filename, title, description, stages, footer):
    height = 114 + len(stages)*112 + 55
    bits = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#2563eb"/></marker></defs>',
            f'<rect width="760" height="{height}" fill="white"/>',
            '<g font-family="Arial, sans-serif" fill="#171717">',
            f'<text x="30" y="42" font-size="27" font-weight="700">{escape(title)}</text>']
    for i, (heading, detail) in enumerate(stages):
        y = 76 + i*112
        bits.extend([f'<rect x="30" y="{y}" width="700" height="86" rx="4" fill="#fafafa" stroke="#d4d4d4"/>',
                     f'<text x="48" y="{y+29}" font-size="23" font-weight="700">{escape(heading)}</text>'])
        for j, line in enumerate(wrap(detail, 68)):
            bits.append(f'<text x="48" y="{y+55+j*22}" font-size="20">{escape(line)}</text>')
        if i < len(stages)-1:
            bits.append(f'<path d="M380 {y+88} V{y+108}" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>')
    bits.append(f'<text x="30" y="{height-30}" font-size="18" fill="#525252">{escape(footer)}</text></g></svg>')
    target=ROOT/'public/images/blogs'/slug/filename
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n'.join(bits)+'\n')
    print(target.relative_to(ROOT))


flow('ai-power-grid-value-chain','value-chain.svg','AI spending meets physical infrastructure',
     'Customer demand supports hardware and infrastructure. Funding, grid access and reliable delivery determine whether spending becomes shareholder cash.',[
         ('Customers and useful AI output','Usage, revenue, utilisation and customer economics'),
         ('Computing, memory and networking','Accelerators, manufacturing, HBM/DRAM, storage and optics'),
         ('Electricity generation and equipment','Generators, turbines, fuel and long-term service'),
         ('Grid, substations and transformers','Connections, transmission, voltage conversion and protection'),
         ('Site power and heat removal','Electrical distribution, cooling systems and fluid networks'),
         ('Supplier earnings and cash','Orders → delivery → profit → reinvestment → collections')],
     'Shared constraints: customer finance, materials, qualification and permits.')
flow('indian-banks-growth-valuation','bank-economics.svg','From deposit franchise to equity value',
     'Deposits finance assets. Net interest and fees fund costs and losses. Capital retention constrains what shareholders can receive.',[
         ('Funding and lending','Deposit cost, loan yield, liquidity and customer mix'),
         ('Core operating profit','Net interest income + recurring fees − operating costs'),
         ('Normalised earnings','Deduct through-cycle credit losses and tax'),
         ('Capital required for growth','Risk-weighted assets, regulatory buffers and transition costs'),
         ('Distributable equity cash','Earnings less additional capital needed; reconcile issuance'),
         ('Valuation','Discount equity cash; cross-check residual income and P/B')],
     'A low P/E is useful only after earnings, book quality and capital reconcile.')
flow('indian-electronics-defence-value-chain','electronics-chain.svg','Where electronics companies retain value',
     'The progression from components to assembly, qualified subsystems and systems can increase value capture, but design ownership and investment needs differ.',[
         ('Materials and components','Conductors, boards, chips, connectors and mechanical inputs'),
         ('Assembly and testing','Procurement, yields, quality, scale and dependable delivery'),
         ('Qualified modules and subsystems','Traceability, engineering, testing and repeat production'),
         ('Complete systems and design','Integration, intellectual property, software and acceptance'),
         ('Lifecycle economics','Support, redesign, upgrades, repairs and working capital')],
     'More complex does not automatically mean more profitable or less replaceable.')
flow('copper-critical-minerals-tieramet','copper-chain.svg','Copper: separate the earning engines',
     'Mining supplies concentrate. Smelting and refining supply metal. Fabricators supply conductors. Recycling returns scrap to material processing.',[
         ('Mining','Payable metal, grades, recovery, mine costs and sustaining capex'),
         ('Smelting and refining','Feed terms, processing charges, energy and by-products'),
         ('Fabrication and conductors','Wires, strips and busbars: volumes and conversion spreads'),
         ('Electrical equipment','Transformers, motors and distribution systems buy conductors'),
         ('Recycling loop','Scrap collection and recovery feed material back into processing'),
         ('Shareholder cash','Deduct inventory funding, customer credit, capex and debt claims')],
     'Recycling is a return loop, not a step after every new equipment sale.')
