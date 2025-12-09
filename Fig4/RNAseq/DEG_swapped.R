# Load necessary libraries
library(DESeq2)
library(ggplot2)
library(ComplexHeatmap)
library(EnhancedVolcano)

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
dds$condition <- relevel(dds$condition, ref = "G")
dds <- DESeq(dds)

# -------- DE Results --------
res <- results(dds, contrast = c("condition", "G", "S"))
res <- na.omit(res)

# Significant genes
sigs <- res[which(res$padj < 0.1 & abs(res$log2FoldChange) >= 0.5), ]
sigs$gene_id <- rownames(sigs)
rownames(sigs) <- NULL
write.csv(sigs, "", row.names = FALSE)

# -------- Annotate DE Results --------
gene_descriptions$gene_id <- rownames(gene_descriptions)
annotated <- merge(sigs, gene_names[, c("gene_id", "gene_name")], by = "gene_id", all.x = TRUE)
final_merged_df <- merge(annotated, gene_descriptions[, c("gene_id", "gene_description")], by = "gene_id", all.x = TRUE)

write.csv(final_merged_df, "", row.names = FALSE)
