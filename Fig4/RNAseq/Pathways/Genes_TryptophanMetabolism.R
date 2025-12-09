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
tyr_kegg_gene_ids <- c(
  "126266708", "126266840", "126267269", "126267271", "126267535",
  "126268186", "126271954", "126271955", "126272299", "126276533",
  "126279031", "126281446", "126282043", "126282050", "126282517",
  "126297520", "126297583", "126297759", "126298269", "126298934",
  "126299105", "126316432", "126318362", "126322552", "126322690",
  "126334549", "126334550", "126335010", "126336244", "126336251",
  "126349195", "126350022", "126364944"
)

# Subset DE results
tyr_res <- res[res$gene_id %in% tyr_kegg_gene_ids, ]
tyr_res <- as.data.frame(tyr_res)  # convert to data frame
tyr_res$gene_id <- rownames(tyr_res)

# ---- Annotate with gene names and descriptions ----
gene_names$gene_id <- rownames(gene_names)
gene_descriptions$gene_id <- rownames(gene_descriptions)

tyr_annotated <- merge(tyr_res, gene_names[, c("gene_id", "gene_name")], by = "gene_id", all.x = TRUE)
tyr_annotated <- merge(tyr_annotated, gene_descriptions[, c("gene_id", "gene_description")], by = "gene_id", all.x = TRUE)

# ---- Save all JH-related genes regardless of significance ----
write.csv(tyr_annotated, "E:/RNASeq/AnalysisCombined/tyr_kegg_genes_all_swapped.csv", row.names = FALSE)