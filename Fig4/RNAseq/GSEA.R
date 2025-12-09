# Load necessary libraries
library(DESeq2)
library(ggplot2)
library(ComplexHeatmap)
library(EnhancedVolcano)
library(ggplot2)
library(dplyr)
library(stringr)

# -----------------------------
# Step 0: Setup
# -----------------------------
# Install required packages if not already installed
if (!requireNamespace("BiocManager", quietly = TRUE)) install.packages("BiocManager")

packages <- c("clusterProfiler", "KEGGREST", "dplyr")
for (pkg in packages) {
  if (!requireNamespace(pkg, quietly = TRUE)) BiocManager::install(pkg)
  library(pkg, character.only = TRUE)
}


# -------- Load Batch 2 --------
file1 <- ''
counts1 <- read.delim(file1, header = TRUE, row.names = 1, sep = '\t')
counts1 <- counts1[, 1:8]
counts1 <- counts1[, !(colnames(counts1) %in% c("D4_1"))]
colnames(counts1) <- paste0(colnames(counts1), "_b1")

# -------- Load Batch 1 --------
file2 <- ''
counts2 <- read.delim(file2, header = TRUE, row.names = 1, sep = ',')
gene_names <- counts2[, 15, drop = FALSE]
gene_descriptions <- counts2[, 22, drop = FALSE]
counts2 <- counts2[, 1:14]
colnames(counts2) <- paste0(colnames(counts2), "_b2")


# -------- Combine Counts --------
common_genes <- intersect(rownames(counts1), rownames(counts2))
counts_combined <- cbind(counts1[common_genes, ], counts2[common_genes, ])

# -------- Filter Out Ribosomal RNA Genes --------
gene_descriptions$gene_id <- rownames(gene_descriptions)
non_rrna_genes <- !grepl("ribosomal RNA", gene_descriptions$gene_description, ignore.case = TRUE)
filtered_genes <- rownames(gene_descriptions)[non_rrna_genes]
counts_combined <- counts_combined[rownames(counts_combined) %in% filtered_genes, ]

# -------- Sample Info (coldata) --------
sample_names <- colnames(counts_combined)
condition <- c(
  rep('S', 4),   # C4_1 to C4_4
  rep('G', 3),   # D4_2 to D4_4
  rep('G', 7),   # A1 to A7
  rep('S', 7)    # B1 to B7
)
batch <- c(rep('batch1', 7), rep('batch2', 14))

coldata <- data.frame(row.names = sample_names, condition = factor(condition), batch = factor(batch))
coldata

# -------- DESeq2 Analysis --------
dds <- DESeqDataSetFromMatrix(countData = counts_combined, colData = coldata, design = ~ batch + condition)
dds <- DESeq(dds)

# -------- DE Results --------
res <- results(dds, contrast = c("condition", "G", "S"))
res <- na.omit(res)

# Create a ranked vector of all genes by log2FC
gene_list <- res$log2FoldChange
names(gene_list) <- rownames(res)
gene_list <- sort(gene_list, decreasing = TRUE)

gsea_res2 <- gseKEGG(
  geneList       = gene_list,
  organism       = "sgre",
  minGSSize      = 10,
  pvalueCutoff   = 1.0,
  pAdjustMethod  = "none",
  use_internal_data = FALSE
)
gsea_df2 <- as.data.frame(gsea_res2)
# Look at the top nominal hits
head(gsea_df2[order(gsea_df2$pvalue), ], 20)

# Prepare the top 20 pathways based on raw p-value
sig_genes <- res %>%
  as.data.frame() %>%
  filter(pvalue < 0.1) %>%
  rownames()

# Calculate number of significant genes in each pathway
top_gsea2 <- gsea_df2 %>%
  arrange(pvalue) %>%
  head(20) %>%
  arrange(NES) %>%
  mutate(
    Short_Description = str_trunc(as.character(Description), width = 20),
    Short_Description = factor(Short_Description, levels = Short_Description),
    # Count how many genes in 'core_enrichment' are significantly differentially expressed
    Sig_Genes_in_Pathway = sapply(strsplit(core_enrichment, "/"), function(genes) {
      sum(genes %in% sig_genes)
    })
  )

# Create SVG plot with corrected size mapping
svg("", width = 1.8, height = 2)
windowsFonts(Arial = windowsFont("Arial"))

ggplot(top_gsea2, aes(x = NES, y = Short_Description, size = Sig_Genes_in_Pathway, color = pvalue)) +
  geom_point() +
  scale_color_gradient(low = "#ff0066", high = "#00e6e6", name = "P-value") +
  scale_size_continuous(name = "Sig. Genes (p < 0.1)", range = c(0.3, 2)) +
  xlim(-2, 2) +
  theme_minimal(base_size = 8) +
  theme(
    text = element_text(family = "Arial", size = 8),
    axis.text = element_text(size = 8, family = "Arial"),
    axis.title = element_text(size = 8, family = "Arial"),
    legend.text = element_text(size = 8, family = "Arial"),
    legend.title = element_text(size = 8, family = "Arial"),
    panel.border = element_blank(),
    panel.grid.major = element_blank(),
    panel.grid.minor = element_blank(),
    axis.line = element_line(color = "black", size = 2),
    axis.line.y.right = element_blank(),
    axis.line.x.top = element_blank(),
    plot.title = element_blank(),
    axis.title.x = element_blank(),
    axis.title.y = element_blank(),
    legend.position = "none"
  )
dev.off()
