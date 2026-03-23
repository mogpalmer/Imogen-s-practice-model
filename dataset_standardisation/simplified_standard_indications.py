import pandas as pd

# ══════════════════════════════════════════════════════════════════════════════
# PART 1: STANDARDISE INDICATION NAMES
# Maps raw strings from your dataset → clean, consistent names
# ══════════════════════════════════════════════════════════════════════════════

INDICATION_MAP = {

    # ── Age-related Macular Degeneration / Ophthalmology ──
    'AMD':                                          'Age-related Macular Degeneration (AMD)',
    'VMA':                                          'Vitreomacular Adhesion (VMA)',

    # ── Asthma ──
    'Asthma':                                       'Asthma',
    'Asthma and chronic idiopathic urticaria':      'Asthma and Chronic Idiopathic Urticaria',

    # ── Breast Cancer ──
    'Breast cancer':                                'Cancer: Breast Cancer',
    'Cancer: Breast cancer':                        'Cancer: Breast Cancer',
    'Cancer: breast cancer':                        'Cancer: Breast Cancer',
    'Cancer: HER2-positive breast cancer':          'Cancer: Breast Cancer',

    # ── Blood Cancers ──
    'Cancer: Leukemia':                             'Cancer: Leukaemia',
    'Cancer: Chronic Myeloid Leukemia (CML)':       'Cancer: Chronic Myeloid Leukaemia (CML)',
    'Cancer: Chronic Lymphocytic Leukemia (CLL); Mantle Cell Lymphoma (MCL); WaldenstrÃ¶mâ€™s Macroglobulinemia (WM); Marginal zone lymphoma; chronic graft versus host disease (cGVHD)':
                                                    "Cancer: CLL; MCL; Waldenström's Macroglobulinemia; Marginal Zone Lymphoma; cGVHD",
    'Cancer: Follicular Lymphoma; Chronic Lymphocytic Lymphoma (off label, MS)':
                                                    'Cancer: Follicular Lymphoma; Chronic Lymphocytic Lymphoma',
    'Cancer: non-Hodgkinâ€™s lymphoma; chronic lymphocytic leukemia':
                                                    "Cancer: Non-Hodgkin's Lymphoma; Chronic Lymphocytic Leukaemia",
    'Cancer: Relapsed or Refractory Hodgkin Lymphoma':
                                                    'Cancer: Hodgkin Lymphoma (Relapsed/Refractory)',
    'Cancer: Cutaneous T-Cell Lymphoma':            'Cancer: Cutaneous T-Cell Lymphoma',
    'Cancer: Multiple Myeloma':                     'Cancer: Multiple Myeloma',
    'Cancer; multiple myeloma; Kaposi sarcoma (KS)':
                                                    'Cancer: Multiple Myeloma; Kaposi Sarcoma',
    'Cancer; multiple myeloma; myelodysplastic syndomes; mantel cell lymphomap; follicular lymphoma':
                                                    'Cancer: Multiple Myeloma; Myelodysplastic Syndromes; Mantle Cell Lymphoma; Follicular Lymphoma',
    'Myelofibrosis; polycythemia vera':             'Cancer: Myelofibrosis; Polycythaemia Vera',

    # ── Lung Cancer ──
    'Cancer: Advanced nonsquamous non-small Cell Lung Cancer (NSCLC)':
                                                    'Cancer: Non-Small Cell Lung Cancer (NSCLC)',
    'Cancer: NSCLC':                                'Cancer: Non-Small Cell Lung Cancer (NSCLC)',
    'Cancer: Non-Small Cell Lung Cancer':           'Cancer: Non-Small Cell Lung Cancer (NSCLC)',
    'Cancer: non-small-cell lung carcinomas ':      'Cancer: Non-Small Cell Lung Cancer (NSCLC)',

    # ── Melanoma ──
    'Cancer: Melanoma':                             'Cancer: Melanoma',

    # ── GI Cancers ──
    'Cancer: metastatic colorectal cancer (mCRC)':  'Cancer: Metastatic Colorectal Cancer (mCRC)',
    'Cancer: GIST':                                 'Cancer: Gastrointestinal Stromal Tumour (GIST)',

    # ── Kidney / Renal Cancers ──
    'Cancer: Kidney cancer':                        'Cancer: Renal Cell Carcinoma',
    'Cancer: Kidney; Gastrointestinal Stromal Tumor; Advanced Pancreatic NET':
                                                    'Cancer: Renal Cell Carcinoma; GIST; Advanced Pancreatic NET',
    'Cancer: Hepatocellular carcinoma (HCC); renal cell carcinoma (RCC); thyroid carcinoma (DTC)':
                                                    'Cancer: Hepatocellular Carcinoma; Renal Cell Carcinoma; Thyroid Carcinoma',
    'Cancer: advanced renal carcinoma, advanced soft tissue sarcoma':
                                                    'Cancer: Advanced Renal Carcinoma; Advanced Soft Tissue Sarcoma',

    # ── Other Solid Tumours ──
    'Cancer: Thyroid':                              'Cancer: Thyroid',
    'Cancer: advanced basal cell carcinoma':        'Cancer: Advanced Basal Cell Carcinoma',
    'Cancer: prostate':                             'Cancer: Prostate Cancer',
    'Cancer: prostate, testicular':                 'Cancer: Prostate Cancer; Testicular Cancer',
    'Prostate cancer':                              'Cancer: Prostate Cancer',
    'Cancer; severe neutropenia':                   'Cancer: Severe Neutropenia',

    # ── Broad / Multi-indication Oncology ──
    # (includes ALL, the Breast/Kidney/Pancreatic drug, and multi-indication immunotherapy)
    'Cancer: ALL':
                                                    'Cancer: Mixed Indications',
    'Cancer: Breast/Kidney/Pancreatic; Advanced GI/Lung NET; Renal Angiomyolipoma With Tuberous Sclerosis Complex; SEGA With Tuberous Sclerosis Complex':
                                                    'Cancer: Mixed Indications',
    'Cancer':
                                                    'Cancer: Mixed Indications',
    'Cancer: melanoma; non-small cell lung cancer; Hodgkin lympoma; non-epitheloid malignant pleural mesothelioma; urothelial cancer; head and neck squamous cell carcinoma; renal cell carcinoma; oesophageal cancer; gastro-oesophageal junction adenocarcinoma; breast cancer; endometrial carcinoma; cervical cancer; biliary tract cancer; microsite instability-high cancer':
                                                    'Cancer: Mixed Indications',

    # ── COPD ──
    'COPD':                                         'Chronic Obstructive Pulmonary Disease (COPD)',

    # ── COVID-19 ──
    'COVID 19':                                     'COVID-19',
    'COVID-19 vaccine':                             'COVID-19 Vaccine',

    # ── CNS Imaging ──
    'CNS imaging':                                  'CNS Imaging',

    # ── Cardiovascular ──
    'Acute coronary syndrome':                      'Acute Coronary Syndrome',
    'Heart disease':                                'Heart Disease',
    'Heart Disease: Stroke':                        'Heart Disease / Stroke',
    'Stroke':                                       'Stroke',
    'HTN':                                          'Hypertension (HTN)',
    'hypertriglyceridemia':                         'Hypertriglyceridemia',

    # ── DVT (new standalone group) ──
    'Deep vein thrombosis':                         'Deep Vein Thrombosis (DVT)',
    'Treatment of DVT':                             'Deep Vein Thrombosis (DVT)',

    # ── Cystic Fibrosis ──
    'CF: Cystic Fibrosis':                          'Cystic Fibrosis (CF)',

    # ── Diabetes ──
    'Diabetes':                                     'Diabetes',
    'Type 2 Diabetes':                              'Diabetes: Type 2',

    # ── Rare / Genetic Diseases ──
    'Duchenne muscular dystrophy (DMD)':            'Duchenne Muscular Dystrophy (DMD)',
    'Fabry Disease':                                'Fabry Disease',
    'Gaucher Disease':                              'Gaucher Disease',
    'Pompe disease':                                'Pompe Disease',
    'NAGS deficiency':                              'NAGS Deficiency',
    'PNH; aHUS':                                    'Paroxysmal Nocturnal Haemoglobinuria (PNH); Atypical HUS',
    'Hereditary Angioedema':                        'Hereditary Angioedema',
    'Lennox-Gastaut Syndrome':                      'Lennox-Gastaut Syndrome',
    'SMA: Spinal muscular atrophy':                 'Spinal Muscular Atrophy (SMA)',
    'Spinal muscular atrophy (SMA)':                'Spinal Muscular Atrophy (SMA)',

    # ── Dermatology / Musculoskeletal (kept separate per your instruction) ──
    "Dupuytren's disease":                          "Dupuytren's Disease",
    'Cervical distonia':                            'Cervical Dystonia',
    'Osteoperosis':                                 'Osteoporosis',
    'gout':                                         'Gout',

    # ── Rheumatology / Immunology (psoriasis added to this group) ──
    'Rheumatoid arthritis':                         'Rheumatoid Arthritis',
    'Rheumatoid arthritis (initial indication, now many more)':
                                                    'Rheumatoid Arthritis',
    'Rheumatoid Arthritics; Plaque Psoriasis; Psoriaric Arthritics; Ankylosing Spondylitisl Juvenile Idiopathic Arthritis':
                                                    'Rheumatoid Arthritis; Plaque Psoriasis; Psoriatic Arthritis; Ankylosing Spondylitis; Juvenile Idiopathic Arthritis',
    "Crohn's disease; pediatric Crohn's disease; ulcerative colitis; rheumatoid arthritis, psoriatic arthritis; Ankylosing spondylitis; plaque psoriasis":
                                                    "Crohn's Disease; Ulcerative Colitis; Rheumatoid Arthritis; Psoriatic Arthritis; Ankylosing Spondylitis; Plaque Psoriasis",
    'psoriasis and psoriatic arthritis.':           'Psoriasis and Psoriatic Arthritis',

    # ── GI / Bowel ──
    'Constipation: Irritalble Bowel Syndrome (IBS); Chronic Idiopathic constipation (CIC); Functional constipation (FC)':
                                                    'Irritable Bowel Syndrome (IBS); Chronic Idiopathic Constipation (CIC)',

    # ── Infectious Disease (kept separate per your instruction) ──
    'HIV':                                          'HIV',
    'HCV':                                          'Hepatitis C (HCV)',
    'HPV':                                          'Human Papillomavirus (HPV)',
    'Acute skin infections, community-acquired pneumonia':
                                                    'Acute Skin Infections; Community-acquired Pneumonia',
    'Invasive disease ':                            'Invasive Disease',

    # ── Multiple Sclerosis ──
    'MS: Multiple Sclerosis':                       'Multiple Sclerosis (MS)',

    # ── Mental Health (kept separate per your instruction) ──
    'Mental illness: MDD':                          'Mental Illness: Major Depressive Disorder (MDD)',
    'Mental illness: Schizophrenia':                'Mental Illness: Schizophrenia',
    'Restless Legs Syndrome':                       'Restless Legs Syndrome',

    # ── Other (kept separate per your instruction) ──
    'Erectile Dysfunction':                         'Erectile Dysfunction',
    'Female birth control':                         'Female Birth Control',
}


# ══════════════════════════════════════════════════════════════════════════════
# PART 2: THERAPEUTIC AREA GROUPS
# Maps standardised indication names → a broader group for modelling
# Drugs within the same group will be averaged together in your regression model
# ══════════════════════════════════════════════════════════════════════════════

INDICATION_GROUP_MAP = {

    # ── Cancer: Breast Cancer ──────────────────────────────────────────────────
    'Cancer: Breast Cancer':                        'Cancer: Breast Cancer',

    # ── Cancer: Blood / Haematological ────────────────────────────────────────
    # Rationale: blood cancers share similar market dynamics — specialist-driven,
    # often orphan-designated, with steep early ramp-ups and long tails.
    'Cancer: Leukaemia':                                                        'Cancer: Haematological',
    'Cancer: Leukaemia (ALL)':                                                  'Cancer: Haematological',
    'Cancer: Chronic Myeloid Leukaemia (CML)':                                  'Cancer: Haematological',
    "Cancer: CLL; MCL; Waldenström's Macroglobulinemia; Marginal Zone Lymphoma; cGVHD":
                                                                                'Cancer: Haematological',
    'Cancer: Follicular Lymphoma; Chronic Lymphocytic Lymphoma':                'Cancer: Haematological',
    "Cancer: Non-Hodgkin's Lymphoma; Chronic Lymphocytic Leukaemia":            'Cancer: Haematological',
    'Cancer: Hodgkin Lymphoma (Relapsed/Refractory)':                           'Cancer: Haematological',
    'Cancer: Cutaneous T-Cell Lymphoma':                                        'Cancer: Haematological',
    'Cancer: Multiple Myeloma':                                                 'Cancer: Haematological',
    'Cancer: Multiple Myeloma; Kaposi Sarcoma':                                 'Cancer: Haematological',
    'Cancer: Multiple Myeloma; Myelodysplastic Syndromes; Mantle Cell Lymphoma; Follicular Lymphoma':
                                                                                'Cancer: Haematological',
    'Cancer: Myelofibrosis; Polycythaemia Vera':                                'Cancer: Haematological',

    # ── Cancer: Lung ──────────────────────────────────────────────────────────
    'Cancer: Non-Small Cell Lung Cancer (NSCLC)':   'Cancer: Lung',

    # ── Cancer: Melanoma ──────────────────────────────────────────────────────
    'Cancer: Melanoma':                             'Cancer: Melanoma',

    # ── Cancer: GI ────────────────────────────────────────────────────────────
    # Rationale: colorectal and GIST have comparable market sizes and specialist
    # prescribing patterns, making them a reasonable modelling cluster.
    'Cancer: Metastatic Colorectal Cancer (mCRC)':  'Cancer: Gastrointestinal',
    'Cancer: Gastrointestinal Stromal Tumour (GIST)':
                                                    'Cancer: Gastrointestinal',

    # ── Cancer: Renal / Urological ────────────────────────────────────────────
    'Cancer: Renal Cell Carcinoma':                                             'Cancer: Renal / Urological',
    'Cancer: Renal Cell Carcinoma; GIST; Advanced Pancreatic NET':              'Cancer: Renal / Urological',
    'Cancer: Hepatocellular Carcinoma; Renal Cell Carcinoma; Thyroid Carcinoma':'Cancer: Renal / Urological',
    'Cancer: Advanced Renal Carcinoma; Advanced Soft Tissue Sarcoma':           'Cancer: Renal / Urological',
    'Cancer: Prostate Cancer':                                                  'Cancer: Renal / Urological',
    'Cancer: Prostate Cancer; Testicular Cancer':                               'Cancer: Renal / Urological',

    # ── Cancer: Other Solid Tumours ───────────────────────────────────────────
    'Cancer: Thyroid':                              'Cancer: Other Solid Tumour',
    'Cancer: Advanced Basal Cell Carcinoma':        'Cancer: Other Solid Tumour',
    'Cancer: Severe Neutropenia':                   'Cancer: Other Solid Tumour',

    # ── Cancer: Mixed / Multi-indication ─────────────────────────────────────
    'Cancer: Mixed Indications':                    'Cancer: Mixed Indications',
    'Cancer: Melanoma; NSCLC; Hodgkin Lymphoma; Mesothelioma; Urothelial; Head & Neck; RCC; Oesophageal; Gastric; Breast; Endometrial; Cervical; Biliary; MSI-H':
                                                    'Cancer: Mixed Indications',

    # ── Respiratory ───────────────────────────────────────────────────────────
    # Rationale: asthma, COPD and CF all have large chronic patient populations
    # with similar long-duration revenue curves.
    'Asthma':                                       'Respiratory',
    'Asthma and Chronic Idiopathic Urticaria':      'Respiratory',
    'Chronic Obstructive Pulmonary Disease (COPD)': 'Respiratory',
    'Cystic Fibrosis (CF)':                         'Respiratory',

    # ── Cardiovascular ────────────────────────────────────────────────────────
    # Rationale: broad CV indications (HTN, heart disease, stroke, dyslipidaemia)
    # tend to be large primary-care markets with similar revenue trajectories.
    'Heart Disease':                                'Cardiovascular',
    'Heart Disease / Stroke':                       'Cardiovascular',
    'Stroke':                                       'Cardiovascular',
    'Hypertension (HTN)':                           'Cardiovascular',
    'Hypertriglyceridemia':                         'Cardiovascular',

    # ── DVT (standalone — anticoagulants have distinct revenue dynamics) ───────
    'Deep Vein Thrombosis (DVT)':                   'Deep Vein Thrombosis (DVT)',

    # ── Acute Coronary Syndrome (standalone per your instruction) ─────────────
    'Acute Coronary Syndrome':                      'Acute Coronary Syndrome',

    # ── Diabetes ──────────────────────────────────────────────────────────────
    'Diabetes':                                     'Diabetes',
    'Diabetes: Type 2':                             'Diabetes',

    # ── Rare / Genetic Diseases ───────────────────────────────────────────────
    # Rationale: enzyme replacement and gene therapies share orphan market
    # characteristics — very high per-patient revenue, smaller volumes,
    # slow but steady trajectories.
    'Duchenne Muscular Dystrophy (DMD)':            'Rare / Genetic Disease',
    'Fabry Disease':                                'Rare / Genetic Disease',
    'Gaucher Disease':                              'Rare / Genetic Disease',
    'Pompe Disease':                                'Rare / Genetic Disease',
    'NAGS Deficiency':                              'Rare / Genetic Disease',
    'Paroxysmal Nocturnal Haemoglobinuria (PNH); Atypical HUS':
                                                    'Rare / Genetic Disease',
    'Hereditary Angioedema':                        'Rare / Genetic Disease',
    'Lennox-Gastaut Syndrome':                      'Rare / Genetic Disease',
    'Spinal Muscular Atrophy (SMA)':                'Rare / Genetic Disease',

    # ── Rheumatology / Immunology ─────────────────────────────────────────────
    # Rationale: RA, psoriasis and IBD drugs (especially biologics like TNF
    # inhibitors) follow very similar blockbuster revenue trajectories and are
    # often the same molecules with expanded indications.
    'Rheumatoid Arthritis':                         'Rheumatology / Immunology',
    'Rheumatoid Arthritis; Plaque Psoriasis; Psoriatic Arthritis; Ankylosing Spondylitis; Juvenile Idiopathic Arthritis':
                                                    'Rheumatology / Immunology',
    "Crohn's Disease; Ulcerative Colitis; Rheumatoid Arthritis; Psoriatic Arthritis; Ankylosing Spondylitis; Plaque Psoriasis":
                                                    'Rheumatology / Immunology',
    'Psoriasis and Psoriatic Arthritis':            'Rheumatology / Immunology',

    # ── GI / Bowel ────────────────────────────────────────────────────────────
    'Irritable Bowel Syndrome (IBS); Chronic Idiopathic Constipation (CIC)':
                                                    'Gastrointestinal',

    # ── Multiple Sclerosis ────────────────────────────────────────────────────
    'Multiple Sclerosis (MS)':                      'Multiple Sclerosis (MS)',

    # ── Infectious Disease ────────────────────────────────────────────────────
    # Kept separate per your instruction — very different market dynamics
    'HIV':                                          'HIV',
    'Hepatitis C (HCV)':                            'Hepatitis C (HCV)',
    'Human Papillomavirus (HPV)':                   'Human Papillomavirus (HPV)',
    'Acute Skin Infections; Community-acquired Pneumonia':
                                                    'Infectious Disease: Other',
    'Invasive Disease':                             'Infectious Disease: Other',

    # ── COVID-19 ──────────────────────────────────────────────────────────────
    'COVID-19':                                     'COVID-19',
    'COVID-19 Vaccine':                             'COVID-19',

    # ── Ophthalmology ─────────────────────────────────────────────────────────
    'Age-related Macular Degeneration (AMD)':       'Ophthalmology',
    'Vitreomacular Adhesion (VMA)':                 'Ophthalmology',
    'CNS Imaging':                                  'CNS / Neurology: Imaging',

    # ── Mental Health (kept separate per your instruction) ────────────────────
    'Mental Illness: Major Depressive Disorder (MDD)':  'Mental Illness: MDD',
    'Mental Illness: Schizophrenia':                    'Mental Illness: Schizophrenia',

    # ── Kept standalone per your instruction ──────────────────────────────────
    'Restless Legs Syndrome':                       'Restless Legs Syndrome',
    'Erectile Dysfunction':                         'Erectile Dysfunction',
    'Female Birth Control':                         'Female Birth Control',
    "Dupuytren's Disease":                          "Dupuytren's Disease",
    'Cervical Dystonia':                            'Cervical Dystonia',
    'Osteoporosis':                                 'Osteoporosis',
    'Gout':                                         'Gout',
}


# ══════════════════════════════════════════════════════════════════════════════
# PART 3: APPLY BOTH MAPPINGS TO YOUR EXCEL FILE
# ══════════════════════════════════════════════════════════════════════════════

def standardise_and_group_indications(input_path, standardised_output_path, grouped_output_path):
    """
    Reads your Excel file, applies:
      1. INDICATION_MAP  → standardises raw indication strings, saved as one Excel
      2. INDICATION_GROUP_MAP → adds 'Indication_Group' column, saved as a second Excel
    """
    print(f"Loading: {input_path}\n")
    df = pd.read_excel(input_path)

    if 'Indication' not in df.columns:
        raise ValueError(f"'Indication' column not found. Columns present: {df.columns.tolist()}")

    # Strip stray whitespace that could break matching
    df['Indication'] = df['Indication'].str.strip()

    # ── Step 1: Standardise indication names ──────────────────────────────────
    unmapped_names = df[~df['Indication'].isin(INDICATION_MAP.keys())]['Indication'].unique()
    if len(unmapped_names) > 0:
        print(f"⚠️  {len(unmapped_names)} indication(s) not in INDICATION_MAP (left unchanged):")
        for ind in sorted(unmapped_names):
            print(f"   '{ind}'")
    else:
        print("✅ All indications matched in INDICATION_MAP.")

    df['Indication'] = df['Indication'].map(INDICATION_MAP).fillna(df['Indication'])

    # ── Step 2: Save the standardised file ────────────────────────────────────
    df.to_excel(standardised_output_path, index=False)
    print(f"\n✅ Standardised file saved to: {standardised_output_path}")
    print(f"   Total rows: {len(df)}")

    # ── Step 3: Add Indication_Group column ───────────────────────────────────
    unmapped_groups = df[~df['Indication'].isin(INDICATION_GROUP_MAP.keys())]['Indication'].unique()
    if len(unmapped_groups) > 0:
        print(f"\n⚠️  {len(unmapped_groups)} standardised indication(s) not in INDICATION_GROUP_MAP:")
        for ind in sorted(unmapped_groups):
            print(f"   '{ind}'")
    else:
        print("✅ All standardised indications matched in INDICATION_GROUP_MAP.")

    df['Indication_Group'] = df['Indication'].map(INDICATION_GROUP_MAP).fillna('Ungrouped')

    # ── Step 4: Reorder columns so Indication_Group sits next to Indication ───
    cols = df.columns.tolist()
    ind_idx = cols.index('Indication')
    cols.insert(ind_idx + 1, cols.pop(cols.index('Indication_Group')))
    df = df[cols]

    # ── Step 5: Save the grouped file ─────────────────────────────────────────
    df.to_excel(grouped_output_path, index=False)
    print(f"\n✅ Grouped file saved to: {grouped_output_path}")
    print(f"\nIndication groups and drug counts:")
    print(df.groupby('Indication_Group')['Drug'].nunique().sort_values(ascending=False).to_string())

    return df


# ── RUN ───────────────────────────────────────────────────────────────────────

input_path               = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Repo\HCA-Horizon-Suite-Intelligence\data\cleaned\drugs_revenue_prepped_cleaned_usd_20260226.xlsx"
standardised_output_path = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Repo\HCA-Horizon-Suite-Intelligence\data\cleaned\drugs_revenue_prepped_cleaned_usd_20260226_standardised.xlsx"
grouped_output_path      = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Repo\HCA-Horizon-Suite-Intelligence\data\cleaned\drugs_revenue_prepped_cleaned_usd_20260226_grouped.xlsx"

df_grouped = standardise_and_group_indications(input_path, standardised_output_path, grouped_output_path)