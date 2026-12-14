# Shop monorepo

Independent Python packages:

- `packages/billing` - invoices and totals
- `packages/web` - storefront pages
- `packages/notify` - customer emails

Each package has its own tests. From the package folder:
`python3 -m unittest discover -s tests`
