import pandas as pd

# ── INDICATION MAPPING DICTIONARY ─────────────────────────────────────────────
# Key = exact string as it appears in your dataset
# Value = standardised name

INDICATION_MAP = {

    # ── Age-related Macular Degeneration ──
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
    'Cancer: Breast/Kidney/Pancreatic; Advanced GI/Lung NET; Renal Angiomyolipoma With Tuberous Sclerosis Complex; SEGA With Tuberous Sclerosis Complex':
                                                    'Cancer: Breast / Kidney / Pancreatic; Advanced GI/Lung NET; Renal Angiomyolipoma; SEGA with Tuberous Sclerosis Complex',

    # ── Blood Cancers ──
    'Cancer: ALL':                                  'Cancer: Leukaemia (ALL)',
    'Cancer: Leukemia':                             'Cancer: Leukaemia',
    'Cancer: Chronic Myeloid Leukemia (CML)':       'Cancer: Chronic Myeloid Leukaemia (CML)',
    'Cancer: Chronic Lymphocytic Leukemia (CLL); Mantle Cell Lymphoma (MCL); WaldenstrÃ¶mâ€™s Macroglobulinemia (WM); Marginal zone lymphoma; chronic graft versus host disease (cGVHD)':
                                                    'Cancer: CLL; MCL; Waldenström\'s Macroglobulinemia; Marginal Zone Lymphoma; cGVHD',
    'Cancer: Follicular Lymphoma; Chronic Lymphocytic Lymphoma (off label, MS)':
                                                    'Cancer: Follicular Lymphoma; Chronic Lymphocytic Lymphoma',
    'Cancer: non-Hodgkinâ€™s lymphoma; chronic lymphocytic leukemia':
                                                    'Cancer: Non-Hodgkin\'s Lymphoma; Chronic Lymphocytic Leukaemia',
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
    'Cancer':                                       'Cancer: Mixed Indications',
    'Cancer: melanoma; non-small cell lung cancer; Hodgkin lympoma; non-epitheloid malignant pleural mesothelioma; urothelial cancer; head and neck squamous cell carcinoma; renal cell carcinoma; oesophageal cancer; gastro-oesophageal junction adenocarcinoma; breast cancer; endometrial carcinoma; cervical cancer; biliary tract cancer; microsite instability-high cancer':
                                                    'Cancer: Melanoma; NSCLC; Hodgkin Lymphoma; Mesothelioma; Urothelial; Head & Neck; RCC; Oesophageal; Gastric; Breast; Endometrial; Cervical; Biliary; MSI-H',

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
    'Deep vein thrombosis':                         'Deep Vein Thrombosis (DVT)',
    'Treatment of DVT':                             'Deep Vein Thrombosis (DVT)',
    'hypertriglyceridemia':                         'Hypertriglyceridemia',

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

    # ── Dermatology / Musculoskeletal ──
    'Dupuytren\'s disease':                         'Dupuytren\'s Disease',
    'Cervical distonia':                            'Cervical Dystonia',         # typo fix
    'Osteoperosis':                                 'Osteoporosis',              # typo fix
    'gout':                                         'Gout',
    'psoriasis and psoriatic arthritis.':           'Psoriasis and Psoriatic Arthritis',

    # ── Rheumatology / Immunology ──
    'Rheumatoid arthritis':                                         'Rheumatoid Arthritis',
    'Rheumatoid arthritis (initial indication, now many more)':     'Rheumatoid Arthritis',
    'Rheumatoid Arthritics; Plaque Psoriasis; Psoriaric Arthritics; Ankylosing Spondylitisl Juvenile Idiopathic Arthritis':
                                                                    'Rheumatoid Arthritis; Plaque Psoriasis; Psoriatic Arthritis; Ankylosing Spondylitis; Juvenile Idiopathic Arthritis',
    'Crohn\'s disease; pediatric Crohn\'s disease; ulcerative colitis; rheumatoid arthritis, psoriatic arthritis; Ankylosing spondylitis; plaque psoriasis':
                                                                    'Crohn\'s Disease; Ulcerative Colitis; Rheumatoid Arthritis; Psoriatic Arthritis; Ankylosing Spondylitis; Plaque Psoriasis',

    # ── GI / Bowel ──
    'Constipation: Irritalble Bowel Syndrome (IBS); Chronic Idiopathic constipation (CIC); Functional constipation (FC)':
                                                    'Irritable Bowel Syndrome (IBS); Chronic Idiopathic Constipation (CIC)',

    # ── Infectious Disease ──
    'HIV':                                          'HIV',
    'HCV':                                          'Hepatitis C (HCV)',
    'HPV':                                          'Human Papillomavirus (HPV)',
    'Acute skin infections, community-acquired pneumonia':
                                                    'Acute Skin Infections; Community-acquired Pneumonia',
    'Invasive disease ':                            'Invasive Disease',

    # ── Multiple Sclerosis ──
    'MS: Multiple Sclerosis':                       'Multiple Sclerosis (MS)',

    # ── Mental Health ──
    'Mental illness: MDD':                          'Mental Illness: Major Depressive Disorder (MDD)',
    'Mental illness: Schizophrenia':                'Mental Illness: Schizophrenia',
    'Restless Legs Syndrome':                       'Restless Legs Syndrome',

    # ── Other ──
    'Erectile Dysfunction':                         'Erectile Dysfunction',
    'Female birth control':                         'Female Birth Control',
}


# ── STANDARDISATION FUNCTION ──────────────────────────────────────────────────

def standardise_indications(input_path, output_path):
    """
    Reads an Excel file, standardises the Indication column using the mapping
    above, and saves the result to a new Excel file.

    Args:
        input_path:  path to your existing Excel file
        output_path: path where the cleaned file will be saved
    """
    print(f"Loading file: {input_path}")
    df = pd.read_excel(input_path)

    # Check the column exists
    if 'Indication' not in df.columns:
        raise ValueError(f"'Indication' column not found. Columns present: {df.columns.tolist()}")

    # Strip accidental leading/trailing whitespace before mapping
    df['Indication'] = df['Indication'].str.strip()

    # Flag any indications not in the map so you can catch new ones
    unmapped = df[~df['Indication'].isin(INDICATION_MAP.keys())]['Indication'].unique()
    if len(unmapped) > 0:
        print(f"\n⚠️  WARNING: {len(unmapped)} unmapped indication(s) found — these will be left unchanged:")
        for ind in sorted(unmapped):
            print(f"   '{ind}'")
    else:
        print("✅ All indications successfully mapped.")

    # Apply the mapping (unmapped values are left as-is)
    df['Indication'] = df['Indication'].map(INDICATION_MAP).fillna(df['Indication'])

    # Save to Excel
    df.to_excel(output_path, index=False)
    print(f"\n✅ Standardised file saved to: {output_path}")
    print(f"   Rows processed: {len(df)}")

    return df


# ── RUN IT ────────────────────────────────────────────────────────────────────

input_path  = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\your_dataset.xlsx"
output_path = r"C:\Users\Ben.Barber\OneDrive - Ipsos\Documents\Extracirriculars\[ML model]\Datasets\your_dataset_standardised.xlsx"

df_standardised = standardise_indications(input_path, output_path)