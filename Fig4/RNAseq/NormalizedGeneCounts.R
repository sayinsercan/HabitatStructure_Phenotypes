# Load necessary libraries
library(DESeq2)
library(ggplot2)
library(ComplexHeatmap)
library(EnhancedVolcano)
library(ggplot2)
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

# -------- DESeq2 Analysis --------
dds <- DESeqDataSetFromMatrix(countData = counts_combined, colData = coldata, design = ~ batch + condition)
dds <- DESeq(dds)

dds_filtered <- dds[, colnames(dds) != "D4_1_b1"]
coldata_filtered <- colData(dds_filtered)

# Get normalized counts
norm_counts <- counts(dds_filtered, normalized = TRUE)

# Loop through each gene

genes_of_interest <- c(
  "126270657"
)

for (gene_id in genes_of_interest) {
  gene_counts <- data.frame(
    count = norm_counts[gene_id, ],
    sample = colnames(norm_counts),
    condition = coldata_filtered$condition,
    batch = coldata_filtered$batch
  )
  
  p <- ggplot(gene_counts, aes(x = condition, y = count, fill = condition)) +
    geom_boxplot(outlier.shape = NA, alpha = 0.5, size = 1) +
    geom_jitter(aes(shape = batch), width = 0.2, size = 0.8, alpha = 0.8, stroke = 1.5) +
    labs(x = NULL, y = NULL) +
    scale_shape_manual(values = c(16, 17)) +
    theme(
      text = element_text(family = "Arial", size = 8),
      panel.background = element_blank(),
      panel.grid.major = element_blank(),
      panel.grid.minor = element_blank(),
      axis.line.y.left = element_line(color = "black", size = 2, linetype = "solid"),
      axis.line.x.bottom = element_blank(),
      axis.ticks.y.left = element_line(size = 2),
      axis.ticks.x.bottom = element_line(size = 2),
      axis.text.x = element_text(angle = 45, hjust = 1, size = 8),
      axis.text.y = element_text(size = 8),
      axis.title = element_blank(),
      legend.position = "none",
      plot.title = element_blank()
    )
  
  file_path <- paste0("", gene_id, "")
  ggsave(file_path, plot = p, width = 1.2, height = 1.8, units = "in", dpi = 300)
}
