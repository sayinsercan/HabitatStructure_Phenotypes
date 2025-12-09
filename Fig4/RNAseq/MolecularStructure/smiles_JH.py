from rdkit import Chem
from rdkit.Chem import Draw
from rdkit.Chem.Draw import rdMolDraw2D
import os

# Define SMILES for each molecule (corrected JH III)
smiles_dict = {
    "Farnesal": r"CC(=CCC/C(=C/CC/C(=C/C=O)/C)/C)C",
    "Farnesoic_acid": r"CC(=CCC/C(=C/CC/C(=C/C(=O)O)/C)/C)C",
    "Methyl_farnesoate": r"CC(=CCC/C(=C/CC/C(=C/C(=O)OC)/C)/C)C",
    "Juvenile_Hormone_III": r"C/C(=C\CC/C(=C/C(=O)OC)/C)/CC[C@@H]1C(O1)(C)C",
    "Juvenile_Hormone_III_acid": r"C/C(=C\CC/C(=C/C(=O)O)/C)/CC[C@@H]1C(O1)(C)C",
    "Juvenile_Hormone_III_diol": r"C/C(=C\CC/C(=C/C(=O)OC)/C)/CC[C@@H](C(C)(C)O)O"
}

# Output directory
output_dir = r"E:\RNASeq\CodeCombined\svg_outputs"
os.makedirs(output_dir, exist_ok=True)

for name, smiles in smiles_dict.items():
    mol = Chem.MolFromSmiles(smiles)
    Chem.rdDepictor.Compute2DCoords(mol)
    
    drawer = rdMolDraw2D.MolDraw2DSVG(300, 300)
    opts = drawer.drawOptions()
    opts.useBWAtomPalette()  # This forces all atoms to be drawn in black

    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()

    svg = drawer.GetDrawingText()
    with open(os.path.join(output_dir, f"{name}.svg"), "w") as f:
        f.write(svg)

print("Black-and-white SVG files saved in:", output_dir)