from rdkit import Chem
from rdkit.Chem import Draw
from rdkit.Chem.Draw import rdMolDraw2D
import os

# Define SMILES for each molecule (corrected JH III)
smiles_dict = {
    "Glutamine": r"N[C@@H](CCC(N)=O)C(O)=O", 
    "Glutamate": r"N[C@@H](CCC(O)=O)C(O)=O",
    "GABA": r"NCCCC(O)=O",
    "Succinate Semialdehyde": r"[H]C(=O)CCC(O)=O",
    "Succinate": r"OC(=O)CCC(O)=O"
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