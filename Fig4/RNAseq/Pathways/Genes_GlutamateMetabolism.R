# Load necessary libraries
library(DESeq2)
library(ggplot2)
library(ComplexHeatmap)
library(EnhancedVolcano)

# -------- Load Batch 1 --------
file1 <- 'E:/RNASeq/gene_count_round2.xls'
counts1 <- read.delim(file1, header = TRUE, row.names = 1, sep = '\t')
counts1 <- counts1[, 1:8]
counts1 <- counts1[, !(colnames(counts1) %in% c("D4_1"))]
colnames(counts1) <- paste0(colnames(counts1), "_b1")

# -------- Load Batch 2 --------
file2 <- 'E:/RNASeq/gene_count.csv'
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

# -------- DE Results --------
res <- results(dds, contrast = c("condition", "G", "S"))
res <- na.omit(res)

res$gene_id <- rownames(res)

# ---- Subset for ALL JH-related genes ----
glu_kegg_gene_ids <- c(
  "126268518", "126271222", "126272020", "126272037", "126272717", 
  "126272840", "126277960", "126284988", "126298632", "126298809", 
  "126298866", "126298883", "126299043", "126299364", "126304680", 
  "126311233", "126316722", "126317104", "126318286", "126318340", 
  "126318424", "126319940", "126320414", "126322589", "126323252", 
  "126324953", "126330815", "126335878", "126353750", "126354089", 
  "126354697", "126354727", "126354731", "126354736", "126354737", 
  "126354849", "126355139", "126355189", "126355378", "126355781", 
  "126355817", "126355828", "126355867", "126355964", "126356003", 
  "126356262", "126356367", "126363549"
)

# Subset DE results
glu_res <- res[res$gene_id %in% glu_kegg_gene_ids, ]
glu_res <- as.data.frame(glur_res)  # convert to data frame
glu_res$gene_id <- rownames(glu_res)

# ---- Annotate with gene names and descriptions ----
gene_names$gene_id <- rownames(gene_names)
gene_descriptions$gene_id <- rownames(gene_descriptions)

glu_annotated <- merge(glu_res, gene_names[, c("gene_id", "gene_name")], by = "gene_id", all.x = TRUE)
glu_annotated <- merge(glu_annotated, gene_descriptions[, c("gene_id", "gene_description")], by = "gene_id", all.x = TRUE)

# ---- Save all JH-related genes regardless of significance ----
write.csv(glu_annotated, "E:/RNASeq/AnalysisCombined/glu_kegg_genes_all_swapped.csv", row.names = FALSE)