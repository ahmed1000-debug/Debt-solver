# Egyptian lender reference sources

Checked: **18 December 2026**. The eight entries are based on official provider publications or FAQs, not generated financial rates. They identify product families, not personalized offers. These data are not an underwriting quote, an eligibility decision, or a recommendation for a lender.

## Fields and units

- `admin_fee_pct`: percentage points (0 means 0%, not unknown). If the provider has multiple plans or the applicable percentage is unavailable, the value is `null`.
- `markup_range`: advertised markup/interest range as percentage points, **not APR**; excludes separate fees. No annual or flat-rate estimate is invented. Only Sympl's zero-interest claim is stored.
- `early_settlement_rule`: text limited to the published product terms; null when no usable rule was verified.
- `type`: matches the project debt category (`bnpl` for installment providers, `loan` for banks).
- `last_checked`: date on which the linked source was reviewed, not a guarantee that the offer is unchanged.
- `null` means unknown or not generalizable — never zero. The AI must ask for the user's actual contract and pass its figures to Hamza's finance engine. Never substitute reference terms for actual debt terms.

| Entry | Official source | Evidence and qualification |
|---|---|---|
| Valu | [1H25 earnings report](https://www.valu.com.eg/pdfs/Earnings%20Report%201H25.pdf#page=6) | Installment financing is offered; no universal fee, markup or settlement rate identified in the report. |
| Contact | [Contact shopping finance](https://contact.eg/en/products/contact-now?lang=ar) | Consumer goods can be purchased in installments; universal numeric cost terms not provided. |
| Souhoola | [Official FAQ](https://www.souhoola.com/faq) | Financing and merchant-specific fee/interest waivers are described. A temporary waiver is not a typical rate. |
| Sympl | [Official FAQ](https://sympl.ai/faqs/) | Advertises no interest but a separate one-time service fee may apply; no standard percentage confirmed. The app allows full early settlement. Zero advertised interest does NOT mean zero total cost. |
| AMAN | [Installment limit service](https://aman.eg/en/service/get-aman-installment-limit/) | Plans depend on the item and price; exact cost terms must be obtained for the particular purchase. |
| Halan | [Consumer finance](https://halan.com/personal-lending/) | The described BNPL product advertises no administration fees; this does not establish an interest rate or settlement fee for other Halan products. |
| CIB | [Personal loan fees and charges](https://www.cibeg.com/en/personal/epp/personal) | Published standard secured/unsecured segments for terms up to eight years show administration fees of 1.25%–2%; the page separately lists 1% for qualifying online unsecured loans, 2.5% for terms over eight through twelve years, and 3% for terms over twelve years. The generic percentage remains null because the fee is not universal. The page gives distinct secured/unsecured standard settlement and buyout charges; see the qualified text in JSON. Interest/markup not inferred. |
| Banque Misr | [Personal loans notice](https://www.banquemisr.com/en/Home/SMEs/Retail-Banking/Pages/Personal-Loan?sc_lang=ar-EG) | The Arabic notice specifies separate early-payment commissions for personal-guarantee loans paid in cash versus through another bank. It does not identify a universal administration fee or markup. |

Refresh the sources before using the app outside the classroom. All seed debt balances, payment amounts and fees below the API layer are fictional examples, not these providers' real terms.
