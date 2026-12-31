/* Carbon Docs · AI Engineer book data.
   volumes[].modules[].topics[] = {n: topic number, case id (A) or build id (B), t: title, l: level (Core, Senior, Extra), s: subtopics in order}.
   modules[].h: ids of the hands-on builds that go with the module.
   pages: topic number -> page file, relative to this folder (ai-engineer/).
   code: short id used in links (#ai-18); base: this folder, relative to the site root. */
(window.BOOKS=window.BOOKS||{})['ai-engineer']={
 "id": "ai-engineer",
 "code": "ai",
 "base": "ai-engineer/",
 "title": "AI Engineer",
 "blurb": "From the maths inside a neural network to running AI agents in production: how models work, building AI applications, serving and safety, then AI system design case studies and hands-on builds.",
 "volumes": [
  {
   "id": "volume-1",
   "name": "Volume 1",
   "title": "How models work",
   "range": "Topics 1–47",
   "modules": [
    {
     "id": "1.1",
     "title": "The maths you actually need",
     "h": [
      "B2"
     ],
     "topics": [
      {
       "n": "1",
       "t": "Vectors, matrices and tensors",
       "l": "Core",
       "s": [
        "A vector as a list of features",
        "Dot product as \"how similar are these two\"",
        "Matrix multiply as many dot products at once",
        "Shapes, broadcasting and reading a shape error",
        "Norms, and cosine similarity vs dot product",
        "Einsum notation for attention code"
       ]
      },
      {
       "n": "2",
       "t": "Matrix structure: rank, eigenvectors and SVD",
       "l": "Senior",
       "s": [
        "Rank as \"how much real information\"",
        "Eigenvectors as directions that only stretch",
        "The SVD as rotate, stretch, rotate",
        "Keeping only the biggest parts (low-rank approximation)",
        "Why this is the idea behind PCA and LoRA",
        "Condition number and unstable maths"
       ]
      },
      {
       "n": "3",
       "t": "Derivatives and the chain rule",
       "l": "Core",
       "s": [
        "Slope as \"which way is downhill\"",
        "Partial derivatives and the gradient vector",
        "The chain rule with a two-step example",
        "Computation graphs",
        "How autograd uses the chain rule",
        "Checking a gradient numerically"
       ]
      },
      {
       "n": "4",
       "t": "Probability and information",
       "l": "Core",
       "s": [
        "Distributions, expectation and variance",
        "Conditional probability and Bayes' rule",
        "Maximum likelihood",
        "Softmax, turning scores into probabilities",
        "Entropy, cross-entropy and KL divergence",
        "Perplexity and what a value of 20 means"
       ]
      },
      {
       "n": "5",
       "t": "Statistics for experiments",
       "l": "Senior",
       "s": [
        "Samples vs the whole population",
        "Confidence intervals",
        "Significance tests and p-values",
        "Bootstrapping when there is no neat formula",
        "How many examples you need to detect a 2% change",
        "Comparing many variants without fooling yourself"
       ]
      }
     ]
    },
    {
     "id": "1.2",
     "title": "Machine learning refresher",
     "h": [
      "B2",
      "B18"
     ],
     "topics": [
      {
       "n": "6",
       "t": "What learning from data means",
       "l": "Core",
       "s": [
        "Supervised, unsupervised, self-supervised and reinforcement learning",
        "Train, validation and test splits",
        "Generalisation vs memorising",
        "Data leakage and how it sneaks in",
        "Time-based and group-based splits",
        "Always starting with a simple baseline"
       ]
      },
      {
       "n": "7",
       "t": "Preparing messy data and features",
       "l": "Core",
       "s": [
        "Missing values and outliers",
        "Turning categories into numbers",
        "Scaling",
        "Dates, text and counts as features",
        "Fitting every step on training data only",
        "Target leakage in features",
        "A clean scikit-learn pipeline"
       ]
      },
      {
       "n": "8",
       "t": "Loss functions and gradient descent",
       "l": "Core",
       "s": [
        "What a loss measures",
        "Mean squared error vs cross-entropy",
        "Full-batch, stochastic and mini-batch descent",
        "Learning rate too high vs too low",
        "Local minima and saddle points",
        "Reading a loss curve"
       ]
      },
      {
       "n": "9",
       "t": "Overfitting, bias and variance",
       "l": "Core",
       "s": [
        "Underfitting vs overfitting on one chart",
        "The bias-variance trade-off",
        "L1 and L2 regularisation",
        "Dropout and early stopping",
        "Cross-validation",
        "Data augmentation",
        "Why huge networks still generalise (double descent)"
       ]
      },
      {
       "n": "10",
       "t": "Evaluation metrics",
       "l": "Core",
       "s": [
        "The confusion matrix",
        "Accuracy and why it lies on rare classes",
        "Precision, recall and F1",
        "ROC-AUC vs PR-AUC",
        "Choosing a threshold from business cost",
        "Calibration, is 80% confident really right 80% of the time",
        "Regression metrics (MAE, RMSE, R²)"
       ]
      },
      {
       "n": "11",
       "t": "Tuning and choosing a model",
       "l": "Senior",
       "s": [
        "Parameters vs hyperparameters",
        "Grid, random and Bayesian search",
        "Nested cross-validation",
        "Early stopping of bad trials",
        "Class imbalance, weights and resampling",
        "When more data beats more tuning"
       ]
      },
      {
       "n": "12",
       "t": "Linear and logistic regression",
       "l": "Core",
       "s": [
        "Fitting a line",
        "From a line to a probability with the sigmoid",
        "The decision boundary",
        "Feature scaling",
        "Reading coefficients",
        "Handling class imbalance",
        "When a simple model beats an LLM"
       ]
      },
      {
       "n": "13",
       "t": "Trees, forests and gradient boosting",
       "l": "Senior",
       "s": [
        "How a tree picks a split",
        "Bagging and random forests",
        "Boosting, fixing the last tree's mistakes",
        "XGBoost and LightGBM settings that matter",
        "Feature importance and its traps",
        "Why boosting still wins on tabular data"
       ]
      },
      {
       "n": "14",
       "t": "Naive Bayes and support vector machines",
       "l": "Extra",
       "s": [
        "Naive Bayes for text",
        "The \"naive\" assumption",
        "The widest-gap idea in SVMs",
        "Support vectors",
        "The kernel trick",
        "Where they still appear in interviews"
       ]
      },
      {
       "n": "15",
       "t": "Explaining a prediction",
       "l": "Senior",
       "s": [
        "Global vs single-prediction explanations",
        "Permutation importance",
        "SHAP values with a worked example",
        "LIME",
        "Misleading explanations",
        "What a bank or regulator asks for"
       ]
      },
      {
       "n": "16",
       "t": "Clustering, nearest neighbours and dimensionality reduction",
       "l": "Senior",
       "s": [
        "K-means step by step",
        "Choosing k",
        "K-nearest neighbours as the ancestor of vector search",
        "PCA as finding the best camera angle",
        "T-SNE and UMAP, and what not to read from them",
        "Clustering user queries to find failure themes"
       ]
      },
      {
       "n": "17",
       "t": "Classic text processing (NLP)",
       "l": "Senior",
       "s": [
        "Cleaning and splitting text",
        "Bag of words and TF-IDF by hand",
        "Text classification with a linear model",
        "Finding names and places (NER)",
        "Topic modelling",
        "When a small classic model beats an LLM on cost",
        "Combining both in one pipeline"
       ]
      }
     ]
    },
    {
     "id": "1.3",
     "title": "Neural networks",
     "h": [
      "B1"
     ],
     "topics": [
      {
       "n": "18",
       "t": "Neurons, layers and activations",
       "l": "Core",
       "s": [
        "One neuron as a weighted vote",
        "Why a single layer can't learn XOR",
        "Depth and what each layer learns",
        "ReLU, GELU and SwiGLU",
        "Counting parameters",
        "The forward pass by hand"
       ]
      },
      {
       "n": "19",
       "t": "Backpropagation",
       "l": "Core",
       "s": [
        "The forward pass stores values",
        "The backward pass shares out the blame",
        "A full worked example on a tiny network",
        "Gradients adding up when a value is reused",
        "Building micrograd",
        "The bugs interviewers plant (missing zero_grad, wrong sign)"
       ]
      },
      {
       "n": "20",
       "t": "Optimisers and learning-rate schedules",
       "l": "Core",
       "s": [
        "Plain SGD and momentum",
        "RMSProp and Adam",
        "AdamW and why weight decay is separate",
        "Warm-up plus cosine decay",
        "Gradient clipping",
        "Gradient accumulation to fake a big batch",
        "Muon and newer optimisers"
       ]
      },
      {
       "n": "21",
       "t": "Making deep networks trainable",
       "l": "Core",
       "s": [
        "Vanishing and exploding gradients",
        "Xavier and He initialisation",
        "Residual connections as a shortcut road",
        "BatchNorm vs LayerNorm vs RMSNorm",
        "Pre-norm vs post-norm",
        "Dropout in modern LLMs"
       ]
      },
      {
       "n": "22",
       "t": "Debugging a training run",
       "l": "Core",
       "s": [
        "Checking the loss at step 0",
        "Overfitting one small batch on purpose",
        "Learning rate too high, too low or stuck",
        "Dead neurons and exploding gradients",
        "Data bugs that look like model bugs",
        "Train vs eval mode",
        "A checklist to say out loud in a debugging round"
       ]
      },
      {
       "n": "23",
       "t": "PyTorch in practice",
       "l": "Core",
       "s": [
        "Tensors, devices and dtypes",
        "Autograd and no_grad",
        "Nn.Module",
        "Dataset and DataLoader",
        "The training loop from memory",
        "Mixed precision",
        "Torch.compile",
        "Finding NaNs and shape bugs",
        "Profiling a slow step",
        "Reading TensorFlow and JAX code"
       ]
      },
      {
       "n": "24",
       "t": "Convolutional networks and computer vision basics",
       "l": "Senior",
       "s": [
        "Convolution as a sliding stamp",
        "Pooling and receptive field",
        "ResNet in one picture",
        "Classification, detection and segmentation",
        "Transfer learning",
        "Augmentation for images",
        "CNN vs vision transformer"
       ]
      },
      {
       "n": "25",
       "t": "Sequence models before transformers",
       "l": "Extra",
       "s": [
        "RNNs and the memory problem",
        "LSTM and GRU gates",
        "Sequence-to-sequence models",
        "The first attention mechanism",
        "Why transformers replaced them (parallel training, long range)"
       ]
      }
     ]
    },
    {
     "id": "1.4",
     "title": "Inside a transformer",
     "h": [
      "B3",
      "B4",
      "B7"
     ],
     "topics": [
      {
       "n": "26",
       "t": "Tokenization",
       "l": "Core",
       "s": [
        "Characters vs words vs subwords",
        "Training BPE merge by merge",
        "Encoding and decoding",
        "Vocabulary size trade-offs",
        "Special tokens and chat templates",
        "Why LLMs miscount letters and stumble on numbers",
        "Why Hindi or Marathi text can cost more tokens than English"
       ]
      },
      {
       "n": "27",
       "t": "Embeddings",
       "l": "Core",
       "s": [
        "One-hot vs dense vectors",
        "Word2Vec and learning from neighbours",
        "The token embedding table",
        "Static vs contextual embeddings (BERT)",
        "Sentence embeddings",
        "Weight tying with the output layer"
       ]
      },
      {
       "n": "28",
       "t": "Self-attention",
       "l": "Core",
       "s": [
        "Query, key and value as a library search",
        "The scaled dot product by hand on three tokens",
        "Why divide by the square root of the key size",
        "The causal mask",
        "Padding masks",
        "Why cost grows with the square of the length"
       ]
      },
      {
       "n": "29",
       "t": "Multi-head attention and its cheaper versions",
       "l": "Core",
       "s": [
        "Why several heads",
        "Splitting and joining the dimensions",
        "Multi-query attention (MQA)",
        "Grouped-query attention (GQA)",
        "Multi-head latent attention (MLA)",
        "Sliding-window and sparse attention",
        "The memory saved per token"
       ]
      },
      {
       "n": "30",
       "t": "Positional information",
       "l": "Core",
       "s": [
        "Why attention alone can't see order",
        "Sinusoidal and learned positions",
        "Rotary embeddings (RoPE) as turning a clock hand",
        "ALiBi",
        "Stretching RoPE to longer contexts (YaRN)",
        "What breaks past the trained length"
       ]
      },
      {
       "n": "31",
       "t": "The full transformer block",
       "l": "Core",
       "s": [
        "The residual stream as a shared notebook",
        "Attention, then feed-forward",
        "The output head",
        "Counting parameters for a 7B model",
        "Counting FLOPs",
        "Encoder-only, decoder-only and encoder-decoder models"
       ]
      },
      {
       "n": "32",
       "t": "Long context",
       "l": "Senior",
       "s": [
        "What limits context length",
        "FlashAttention, same maths with fewer memory trips",
        "\"lost in the middle\"",
        "Context rot",
        "Needle-in-a-haystack tests vs real tasks",
        "The cost of a 200k-token prompt"
       ]
      },
      {
       "n": "33",
       "t": "Mixture of Experts",
       "l": "Senior",
       "s": [
        "Experts and the router",
        "Top-k gating",
        "Load-balancing the experts",
        "Total vs active parameters",
        "Why an 8x7B model runs fast but still needs the memory",
        "What it does to serving"
       ]
      },
      {
       "n": "34",
       "t": "Beyond the transformer",
       "l": "Extra",
       "s": [
        "State-space models (Mamba)",
        "Linear attention",
        "Hybrid models",
        "Diffusion language models",
        "What each trades away",
        "How to talk about them without overclaiming"
       ]
      }
     ]
    },
    {
     "id": "1.5",
     "title": "How an LLM generates text",
     "h": [
      "B5",
      "B8"
     ],
     "topics": [
      {
       "n": "35",
       "t": "From scores to text",
       "l": "Core",
       "s": [
        "The one-token-at-a-time loop",
        "Greedy and beam search",
        "Temperature",
        "Top-k, top-p and min-p",
        "Repetition penalties",
        "Stop conditions and logprobs",
        "Why temperature 0 still isn't fully repeatable"
       ]
      },
      {
       "n": "36",
       "t": "The KV cache",
       "l": "Core",
       "s": [
        "What gets recomputed without it",
        "Prefill vs decode",
        "The size formula (2 × layers × KV heads × head size × tokens × bytes)",
        "A worked example for an 8B model",
        "How GQA shrinks it",
        "What fills the GPU first"
       ]
      },
      {
       "n": "37",
       "t": "Constrained decoding",
       "l": "Senior",
       "s": [
        "JSON mode vs a real schema guarantee",
        "Masking illegal tokens",
        "Grammars and state machines",
        "The speed cost",
        "When constraints hurt answer quality",
        "Handling refusals and cut-off output"
       ]
      },
      {
       "n": "38",
       "t": "Reasoning models",
       "l": "Core",
       "s": [
        "Chain of thought",
        "Spending compute at answer time",
        "Thinking budgets and effort levels",
        "Self-consistency and voting",
        "What thinking tokens cost",
        "When a reasoning model is the wrong choice",
        "Prompting them differently"
       ]
      },
      {
       "n": "39",
       "t": "Why models hallucinate",
       "l": "Core",
       "s": [
        "Next-token training rewards guessing",
        "Knowledge cutoffs",
        "Unsupported vs contradictory answers",
        "Calibration and saying \"I don't know\"",
        "Grounding, tools and verification",
        "Measuring the hallucination rate"
       ]
      }
     ]
    },
    {
     "id": "1.6",
     "title": "How LLMs are trained",
     "h": [
      "B6"
     ],
     "topics": [
      {
       "n": "40",
       "t": "Pretraining data",
       "l": "Senior",
       "s": [
        "Crawling and extraction",
        "Removing duplicates",
        "Quality filters",
        "Mixing sources",
        "Synthetic data and model collapse",
        "Benchmark contamination",
        "Licences and personal data"
       ]
      },
      {
       "n": "41",
       "t": "Pretraining and scaling laws",
       "l": "Senior",
       "s": [
        "The next-token objective",
        "What a loss curve looks like at scale",
        "Chinchilla, balancing data and parameters",
        "Why labs now overtrain small models",
        "Estimating training cost on a napkin",
        "Emergent abilities and the debate"
       ]
      },
      {
       "n": "42",
       "t": "Instruction tuning (SFT)",
       "l": "Core",
       "s": [
        "From text completer to assistant",
        "The chat format",
        "Masking the loss on user turns",
        "Quality over quantity",
        "Synthetic instructions",
        "What SFT can't teach"
       ]
      },
      {
       "n": "43",
       "t": "Preference tuning",
       "l": "Core",
       "s": [
        "Why \"which answer is better\" is easier to label",
        "Reward models",
        "RLHF with PPO",
        "DPO, skipping the reward model",
        "KTO, ORPO and IPO in one line each",
        "Reward hacking and sycophancy",
        "AI feedback and constitutional training"
       ]
      },
      {
       "n": "44",
       "t": "Reinforcement learning for reasoning and agents",
       "l": "Senior",
       "s": [
        "Policy gradients in plain words",
        "Verifiable rewards (RLVR)",
        "GRPO step by step",
        "Writing a good verifier",
        "Environments for multi-step agents",
        "Reward hacking examples",
        "What RL adds beyond SFT and DPO"
       ]
      },
      {
       "n": "45",
       "t": "Distillation and small models",
       "l": "Senior",
       "s": [
        "Teacher and student",
        "Matching probabilities vs copying outputs",
        "Making data with a big model (and its licence terms)",
        "Small models for one narrow task",
        "Running on a phone or laptop",
        "Checking what was lost"
       ]
      },
      {
       "n": "46",
       "t": "Benchmarks and model cards",
       "l": "Core",
       "s": [
        "What the common benchmarks measure (knowledge, coding, agents)",
        "Contamination and saturation",
        "Arena-style human voting",
        "Reading a model card",
        "Why your own eval beats a leaderboard",
        "Explaining a model choice to a manager"
       ]
      },
      {
       "n": "47",
       "t": "How to read an AI paper",
       "l": "Senior",
       "s": [
        "Three passes",
        "Abstract, figures and tables first",
        "Finding the one idea",
        "Checking baselines and ablations",
        "Reproducing a small result",
        "The 15 papers to know (attention, scaling laws, InstructGPT, RAG, LoRA, ReAct, FlashAttention, vLLM, DPO, DeepSeek-R1 and others)"
       ]
      }
     ]
    }
   ]
  },
  {
   "id": "volume-2",
   "name": "Volume 2",
   "title": "Building AI applications",
   "range": "Topics 48–101",
   "modules": [
    {
     "id": "2.1",
     "title": "Working with models",
     "h": [
      "B15"
     ],
     "topics": [
      {
       "n": "48",
       "t": "Model APIs",
       "l": "Core",
       "s": [
        "Messages, roles and system prompts",
        "Tokens in, tokens out and pricing",
        "Streaming",
        "Stop reasons and cut-off answers",
        "Rate limits, retries and backoff",
        "Batch endpoints for cheap offline work",
        "Differences between providers"
       ]
      },
      {
       "n": "49",
       "t": "Choosing a model",
       "l": "Core",
       "s": [
        "Quality, latency and cost on one chart",
        "Open-weight vs hosted",
        "Licences and data residency",
        "Start big then shrink",
        "Reasoning vs fast models",
        "Planning for model retirement and upgrades"
       ]
      },
      {
       "n": "50",
       "t": "Prompt engineering",
       "l": "Core",
       "s": [
        "Clear task, context and format",
        "Examples (few-shot) and how to pick them",
        "Separating instructions from data",
        "Chain of thought and when it's not needed",
        "Splitting one prompt into several",
        "Debugging a prompt step by step",
        "Habits that no longer help"
       ]
      },
      {
       "n": "51",
       "t": "Structured outputs",
       "l": "Core",
       "s": [
        "Why free text breaks code",
        "JSON Schema and Pydantic",
        "Provider schema modes",
        "Validate, repair, retry",
        "Enums and optional fields",
        "Field order and its effect on reasoning",
        "Streaming partial JSON",
        "Extraction at scale"
       ]
      },
      {
       "n": "52",
       "t": "Context engineering",
       "l": "Core",
       "s": [
        "Everything that competes for the window",
        "Giving each part a token budget",
        "Ordering for attention and for cache hits",
        "Loading information just in time",
        "Trimming old tool results",
        "Summarising (compaction) without losing decisions",
        "Measuring what each piece adds"
       ]
      },
      {
       "n": "53",
       "t": "Prompt versioning and automatic optimisation",
       "l": "Senior",
       "s": [
        "Prompts as code, in review and in git",
        "Templates and variables",
        "A prompt registry",
        "Linking versions to eval scores",
        "Rolling back",
        "Optimisers such as DSPy and GEPA",
        "When automatic tuning overfits"
       ]
      },
      {
       "n": "54",
       "t": "Product patterns for AI features",
       "l": "Senior",
       "s": [
        "Deciding whether AI is needed at all",
        "Chat vs inline vs background",
        "Streaming, cancelling and progress",
        "Showing sources and confidence",
        "Easy undo and edit",
        "Collecting useful feedback",
        "Success metrics for an AI feature"
       ]
      }
     ]
    },
    {
     "id": "2.2",
     "title": "Embeddings and vector search",
     "h": [
      "B11"
     ],
     "topics": [
      {
       "n": "55",
       "t": "Embedding models",
       "l": "Core",
       "s": [
        "How contrastive training pulls pairs together",
        "Hard negatives",
        "Choosing a model with benchmarks and your own data",
        "Dimensions and Matryoshka shortening",
        "Query vs document prompts",
        "Multilingual text",
        "Changing models means re-embedding everything"
       ]
      },
      {
       "n": "56",
       "t": "Similarity search",
       "l": "Core",
       "s": [
        "Cosine, dot product and Euclidean distance",
        "Exact search and its cost at 10M vectors",
        "Approximate search (ANN)",
        "Recall@k vs latency",
        "The curse of dimensionality",
        "When brute force is fine"
       ]
      },
      {
       "n": "57",
       "t": "Vector index internals",
       "l": "Senior",
       "s": [
        "HNSW as motorways and side streets",
        "M, efConstruction and efSearch",
        "IVF, clusters and nprobe",
        "Product quantization",
        "Scalar and binary quantization with rescoring",
        "Indexes that live on disk",
        "Memory maths for 100M vectors"
       ]
      },
      {
       "n": "58",
       "t": "Vector databases",
       "l": "Core",
       "s": [
        "Pgvector vs a dedicated database",
        "Qdrant, Weaviate, Milvus, Pinecone and Elasticsearch compared",
        "Filtering before, after or during search",
        "Sharding and replicas",
        "Updates and deletes",
        "Many tenants in one cluster",
        "How to choose"
       ]
      }
     ]
    },
    {
     "id": "2.3",
     "title": "Retrieval-augmented generation (RAG)",
     "h": [
      "B10",
      "B12",
      "B33"
     ],
     "topics": [
      {
       "n": "59",
       "t": "RAG end to end",
       "l": "Core",
       "s": [
        "The open-book exam idea",
        "The indexing path",
        "The query path",
        "A baseline in about 50 lines",
        "Where each step fails",
        "When RAG is the wrong tool"
       ]
      },
      {
       "n": "60",
       "t": "Document parsing and ingestion",
       "l": "Core",
       "s": [
        "PDFs, scans and OCR",
        "Keeping tables and headings",
        "Layout models and vision models",
        "Metadata worth saving",
        "Removing duplicates",
        "Updates and deletes in sync with the source",
        "Re-runnable pipelines"
       ]
      },
      {
       "n": "61",
       "t": "Chunking",
       "l": "Core",
       "s": [
        "Too small vs too big",
        "Fixed, recursive and structure-aware chunks",
        "Semantic chunking",
        "Small-to-big (parent document) retrieval",
        "Late chunking",
        "Adding context to each chunk (contextual retrieval)",
        "Testing chunk sizes with numbers"
       ]
      },
      {
       "n": "62",
       "t": "Keyword and hybrid search",
       "l": "Core",
       "s": [
        "BM25 by hand",
        "Where keywords beat vectors (names, codes, IDs)",
        "Where vectors beat keywords",
        "Learned sparse vectors (SPLADE)",
        "Merging with reciprocal rank fusion",
        "Tuning the weights"
       ]
      },
      {
       "n": "63",
       "t": "Reranking",
       "l": "Core",
       "s": [
        "Bi-encoder vs cross-encoder",
        "The funnel, 1000 to 50 to 5",
        "Late interaction (ColBERT)",
        "Using an LLM to rerank",
        "The latency budget",
        "When reranking doesn't help"
       ]
      },
      {
       "n": "64",
       "t": "Query understanding",
       "l": "Senior",
       "s": [
        "Rewriting a messy question",
        "Using chat history",
        "Several queries in parallel",
        "Breaking a multi-part question down",
        "Searching with a made-up answer (HyDE)",
        "Routing to the right source",
        "Turning words into filters"
       ]
      },
      {
       "n": "65",
       "t": "Grounded answers and citations",
       "l": "Core",
       "s": [
        "Laying out sources in the prompt",
        "Citations the user can check",
        "Handling sources that disagree",
        "Refusing when nothing relevant is found",
        "Checking each claim against its source",
        "Quoting vs paraphrasing"
       ]
      },
      {
       "n": "66",
       "t": "Agentic RAG",
       "l": "Core",
       "s": [
        "Search as a tool the model calls",
        "Deciding when to search again",
        "Self-RAG and corrective RAG",
        "Keyword and file search vs embeddings for agents",
        "Stopping rules and cost limits",
        "From agentic RAG to deep research"
       ]
      },
      {
       "n": "67",
       "t": "GraphRAG and knowledge graphs",
       "l": "Senior",
       "s": [
        "Questions plain RAG can't answer",
        "Extracting entities and relations",
        "Community summaries",
        "Multi-hop queries",
        "Combining graph and vector search",
        "Build and upkeep cost",
        "How to tell if you need it"
       ]
      },
      {
       "n": "68",
       "t": "Questions over databases (text-to-SQL)",
       "l": "Senior",
       "s": [
        "Why embedding rows fails",
        "Finding the right tables",
        "A semantic layer for business terms",
        "Read-only, limited, safe execution",
        "Repairing a broken query from its error",
        "Checking by result, not by text",
        "Saying which data was used"
       ]
      },
      {
       "n": "69",
       "t": "Multimodal RAG",
       "l": "Senior",
       "s": [
        "Searching page images directly (ColPali-style)",
        "Captions vs image embeddings",
        "Charts and diagrams",
        "Audio and video by transcript and timestamp",
        "Storage cost",
        "Showing visual sources"
       ]
      },
      {
       "n": "70",
       "t": "Permissions, freshness and deletion",
       "l": "Senior",
       "s": [
        "Filtering by who is asking",
        "Copying access rules from the source",
        "Keeping tenants apart",
        "Stale answers and re-indexing",
        "Honouring a delete request everywhere",
        "An audit trail of what was retrieved"
       ]
      },
      {
       "n": "71",
       "t": "RAG vs long context vs fine-tuning",
       "l": "Core",
       "s": [
        "Knowledge vs behaviour",
        "The cost maths for each",
        "How prompt caching changes the answer",
        "Combining them",
        "A decision tree",
        "The 60-second interview answer"
       ]
      },
      {
       "n": "72",
       "t": "Debugging a RAG system",
       "l": "Core",
       "s": [
        "Retrieval problem or generation problem",
        "Giving the model the perfect passage as a test",
        "A table of failure types",
        "Fixing in the right order",
        "Reading 50 failures by hand",
        "Proving the fix worked"
       ]
      }
     ]
    },
    {
     "id": "2.4",
     "title": "Agents",
     "h": [
      "B13",
      "B14",
      "B34"
     ],
     "topics": [
      {
       "n": "73",
       "t": "What an agent is",
       "l": "Core",
       "s": [
        "Model, tools and a loop",
        "Workflow vs agent",
        "Levels of autonomy",
        "ReAct, think then act then look",
        "When a plain script is better",
        "Stopping conditions"
       ]
      },
      {
       "n": "74",
       "t": "Workflow patterns",
       "l": "Core",
       "s": [
        "Prompt chaining",
        "Routing",
        "Running parts in parallel",
        "Orchestrator and workers",
        "Generate, then critique",
        "Picking the simplest one that works"
       ]
      },
      {
       "n": "75",
       "t": "Tool calling",
       "l": "Core",
       "s": [
        "How the model asks for a tool",
        "Names, descriptions and schemas that work",
        "Parallel calls",
        "Errors written for the model to read",
        "Making writes safe to repeat",
        "Too many tools and tool search",
        "Calling tools from code"
       ]
      },
      {
       "n": "76",
       "t": "Model Context Protocol (MCP)",
       "l": "Core",
       "s": [
        "The problem it solves",
        "Hosts, clients and servers",
        "Tools, resources and prompts",
        "Local (stdio) vs remote (HTTP) servers",
        "The stateless 2026-07-28 version of the spec",
        "Login and permissions with OAuth",
        "Long tasks and app extensions",
        "Building and testing a server"
       ]
      },
      {
       "n": "77",
       "t": "Agent state and LangGraph",
       "l": "Core",
       "s": [
        "Nodes, edges and shared state",
        "Reducers and parallel branches",
        "Checkpoints and threads",
        "Pausing for a person (interrupts)",
        "Subgraphs and streaming",
        "Time travel for debugging",
        "LangGraph vs plain code vs other agent SDKs"
       ]
      },
      {
       "n": "78",
       "t": "Agent frameworks compared",
       "l": "Core",
       "s": [
        "What a framework gives you, and what it hides",
        "LangChain and LlamaIndex",
        "OpenAI, Claude and Google agent SDKs",
        "Semantic Kernel and Microsoft Agent Framework",
        "CrewAI-style role teams",
        "Building with no framework",
        "Choosing one, and leaving it later"
       ]
      },
      {
       "n": "79",
       "t": "Agent memory",
       "l": "Core",
       "s": [
        "Short-term vs long-term",
        "Facts, events and skills",
        "What to write and when",
        "Finding the right memory again",
        "Updating and forgetting",
        "Files vs database vs vectors",
        "Privacy and poisoned memories"
       ]
      },
      {
       "n": "80",
       "t": "Planning and reflection",
       "l": "Senior",
       "s": [
        "Plan first vs step by step",
        "To-do lists as memory",
        "Re-planning after a surprise",
        "Checking its own work",
        "Search over several attempts",
        "How much thinking to buy"
       ]
      },
      {
       "n": "81",
       "t": "Multi-agent systems",
       "l": "Senior",
       "s": [
        "Supervisor, handoff and peer patterns",
        "Separate contexts as the real benefit",
        "Passing results, not transcripts",
        "Shared state conflicts",
        "The agent-to-agent protocol (A2A)",
        "Token cost compared with one agent",
        "When one agent wins"
       ]
      },
      {
       "n": "82",
       "t": "The agent harness",
       "l": "Senior",
       "s": [
        "Everything around the model",
        "System prompt, tools and permissions",
        "Hooks and automatic checks",
        "Skills loaded on demand",
        "Subagents for messy work",
        "Compaction and progress notes",
        "Keeping work going across many sessions"
       ]
      },
      {
       "n": "83",
       "t": "Durable execution",
       "l": "Senior",
       "s": [
        "What happens when the server restarts at step 14",
        "Checkpoint and resume",
        "Retries without repeating side effects",
        "Workflow engines such as Temporal",
        "Queues and timeouts",
        "Undoing half-finished work",
        "Limits on steps, time and money"
       ]
      },
      {
       "n": "84",
       "t": "Human in the loop",
       "l": "Core",
       "s": [
        "Which actions need approval",
        "Showing a clear preview",
        "Pausing for hours without holding a server",
        "Confidence-based escalation",
        "Learning from corrections",
        "Approval fatigue"
       ]
      },
      {
       "n": "85",
       "t": "Sandboxing and code execution",
       "l": "Senior",
       "s": [
        "Why model-written code is untrusted",
        "Containers vs gVisor vs microVMs",
        "Blocking the network",
        "Keeping secrets outside",
        "CPU, memory and time limits",
        "Clean-up and reuse",
        "The start-up time cost"
       ]
      },
      {
       "n": "86",
       "t": "Browser and computer-use agents",
       "l": "Senior",
       "s": [
        "Page structure vs screenshots",
        "Clicking the right thing",
        "Playwright basics",
        "Logins and CAPTCHAs",
        "Hostile page text",
        "When an API is the better answer"
       ]
      },
      {
       "n": "87",
       "t": "Coding agents",
       "l": "Senior",
       "s": [
        "Finding the right files",
        "Search vs index",
        "Edit formats that apply cleanly",
        "Run the tests, read the error, try again",
        "Fill-in-the-middle for autocomplete",
        "Project instruction files",
        "Reviewing agent-written code"
       ]
      },
      {
       "n": "88",
       "t": "Making agents reliable",
       "l": "Core",
       "s": [
        "95% per step is only 60% over 10 steps",
        "Loops and dead ends",
        "Recovering from a broken SQL tool",
        "Budgets and circuit breakers",
        "Narrowing the job",
        "Replaying real runs as tests"
       ]
      }
     ]
    },
    {
     "id": "2.5",
     "title": "Evals",
     "h": [
      "B17"
     ],
     "topics": [
      {
       "n": "89",
       "t": "Why evals come first",
       "l": "Core",
       "s": [
        "\"Looks good to me\" vs a number",
        "Offline and online evals",
        "Reading failures before choosing metrics",
        "The eval-driven loop",
        "Code checks, people and model judges",
        "What a first eval set of 50 looks like"
       ]
      },
      {
       "n": "90",
       "t": "Building an eval dataset",
       "l": "Core",
       "s": [
        "Sampling real traffic",
        "Edge cases and attacks",
        "Synthetic questions, and checking them",
        "Writing a labelling guide",
        "Agreement between labellers (Cohen's kappa)",
        "Versioning and leakage",
        "When to retire a dataset"
       ]
      },
      {
       "n": "91",
       "t": "Scoring generated text",
       "l": "Core",
       "s": [
        "Exact match and code checks first",
        "BLEU and ROUGE, and their limits",
        "Embedding similarity",
        "Pass/fail vs 1-to-5 scales",
        "Rubrics per requirement",
        "One score vs a scorecard"
       ]
      },
      {
       "n": "92",
       "t": "LLM as a judge",
       "l": "Core",
       "s": [
        "Writing a judge prompt",
        "One answer vs side by side",
        "Position, length and self-preference bias",
        "Measuring the judge against people",
        "Cheap vs strong judges",
        "When not to trust one"
       ]
      },
      {
       "n": "93",
       "t": "Retrieval and RAG metrics",
       "l": "Core",
       "s": [
        "Recall@k and precision@k",
        "MRR and nDCG by hand",
        "Faithfulness",
        "Answer relevancy",
        "Context precision and recall (RAGAS)",
        "Correct refusals",
        "Which metric points to which fix"
       ]
      },
      {
       "n": "94",
       "t": "Agent evals",
       "l": "Core",
       "s": [
        "Did it reach the right end state",
        "Judging the path as well as the result",
        "Right tool, right arguments",
        "Simulated users",
        "Success on every try vs any try",
        "Resettable test environments",
        "Cost and steps per success"
       ]
      },
      {
       "n": "95",
       "t": "Statistics for evals",
       "l": "Senior",
       "s": [
        "How noisy is a 100-example score",
        "Confidence intervals on a pass rate",
        "Paired comparisons",
        "Repeat runs for randomness",
        "Slices by user or topic",
        "Deciding \"is B really better than A\""
       ]
      },
      {
       "n": "96",
       "t": "Release gates",
       "l": "Senior",
       "s": [
        "Evals in CI on every prompt change",
        "Thresholds and must-never-fail cases",
        "Small fast set vs big nightly set",
        "Flaky evals",
        "Keeping cost down",
        "Upgrading a model safely"
       ]
      },
      {
       "n": "97",
       "t": "Online evaluation and A/B tests",
       "l": "Senior",
       "s": [
        "Shadow traffic",
        "Canary release",
        "A/B testing prompts and models",
        "Signals users give without being asked",
        "Thumbs and their bias",
        "Guardrail metrics",
        "When offline and online disagree"
       ]
      }
     ]
    },
    {
     "id": "2.6",
     "title": "Multimodal and voice",
     "h": [
      "B24"
     ],
     "topics": [
      {
       "n": "98",
       "t": "Vision-language models",
       "l": "Senior",
       "s": [
        "Cutting an image into patches (ViT)",
        "CLIP, matching pictures and words",
        "Plugging vision into an LLM",
        "Image tokens and what resolution costs",
        "Documents, charts and screenshots",
        "Common mistakes (counting, small text)"
       ]
      },
      {
       "n": "99",
       "t": "Speech to text and text to speech",
       "l": "Senior",
       "s": [
        "How Whisper-style models work",
        "Word error rate",
        "Streaming vs whole file",
        "Accents, noise and mixed languages",
        "Who is speaking",
        "Natural voices and consent for cloning"
       ]
      },
      {
       "n": "100",
       "t": "Real-time voice agents",
       "l": "Senior",
       "s": [
        "Speech, model, speech vs one speech-to-speech model",
        "A latency budget under a second",
        "Knowing when the user has finished",
        "Letting the user interrupt",
        "WebRTC and phone lines",
        "Tools during a call",
        "Testing voice"
       ]
      },
      {
       "n": "101",
       "t": "Image and video generation",
       "l": "Extra",
       "s": [
        "Diffusion, from noise to picture",
        "Working in a compressed space (VAE)",
        "Guided by text (CFG)",
        "U-Net vs diffusion transformers",
        "Flow matching",
        "LoRA and ControlNet",
        "Serving and safety"
       ]
      }
     ]
    }
   ]
  },
  {
   "id": "volume-3",
   "name": "Volume 3",
   "title": "AI in production",
   "range": "Topics 102–161",
   "modules": [
    {
     "id": "3.1",
     "title": "GPUs and inference maths",
     "h": [
      "B19"
     ],
     "topics": [
      {
       "n": "102",
       "t": "GPUs for AI engineers",
       "l": "Core",
       "s": [
        "CPU vs GPU, a few chefs vs thousands of helpers",
        "Memory size vs memory speed",
        "FLOPs",
        "How GPUs talk to each other",
        "What CUDA and kernels are",
        "Why \"100% utilisation\" can mislead",
        "TPUs and other accelerators",
        "Choosing a card"
       ]
      },
      {
       "n": "103",
       "t": "Memory maths",
       "l": "Core",
       "s": [
        "Bytes per parameter",
        "A 70B model in 16, 8 and 4 bits (140, 70 and 35 GB)",
        "Adding the KV cache",
        "Overhead and headroom",
        "How many users fit",
        "What to do when it doesn't fit"
       ]
      },
      {
       "n": "104",
       "t": "Measuring LLM speed",
       "l": "Core",
       "s": [
        "Time to first token",
        "Time per output token",
        "End-to-end latency",
        "Throughput vs goodput",
        "Prefill is limited by compute, decode by memory speed",
        "Estimating tokens per second from bandwidth",
        "Load testing with realistic lengths"
       ]
      },
      {
       "n": "105",
       "t": "Capacity and cost planning",
       "l": "Senior",
       "s": [
        "From users to tokens per second",
        "Peak factor and headroom",
        "GPUs needed",
        "Cost per million tokens",
        "Own GPUs vs an API, the break-even point",
        "Reserved, on-demand and spot"
       ]
      }
     ]
    },
    {
     "id": "3.2",
     "title": "Serving LLMs",
     "h": [
      "B16",
      "B19"
     ],
     "topics": [
      {
       "n": "106",
       "t": "Batching",
       "l": "Core",
       "s": [
        "Why one request at a time wastes a GPU",
        "Static and dynamic batching",
        "Continuous batching",
        "Chunked prefill",
        "Long prompts blocking short ones",
        "Fairness and preemption",
        "Users waiting synchronously"
       ]
      },
      {
       "n": "107",
       "t": "PagedAttention and vLLM",
       "l": "Core",
       "s": [
        "Memory holes from reserving the maximum",
        "Pages, like an operating system",
        "Sharing pages",
        "What happens when pages run out",
        "The vLLM settings that matter",
        "Reading its metrics"
       ]
      },
      {
       "n": "108",
       "t": "Prefix caching",
       "l": "Core",
       "s": [
        "Reusing the KV cache for repeated prompts",
        "Radix trees (SGLang)",
        "Prompt layout, stable parts first",
        "What providers charge for cached tokens",
        "Routing to the server that has the cache",
        "Moving cache to CPU or disk"
       ]
      },
      {
       "n": "109",
       "t": "Quantization",
       "l": "Core",
       "s": [
        "FP16, BF16, FP8, INT8 and INT4",
        "What rounding does to a model",
        "GPTQ, AWQ and GGUF",
        "Calibration data",
        "Quantizing the KV cache",
        "Measuring the quality lost",
        "When 4-bit isn't faster"
       ]
      },
      {
       "n": "110",
       "t": "Speculative decoding",
       "l": "Senior",
       "s": [
        "A small model drafts, the big one checks",
        "Why the output stays the same",
        "Acceptance rate",
        "Draft heads (Medusa, EAGLE) and multi-token prediction",
        "When it slows you down",
        "Picking the draft length"
       ]
      },
      {
       "n": "111",
       "t": "Splitting prefill and decode",
       "l": "Senior",
       "s": [
        "Why the two phases fight on one GPU",
        "Separate pools",
        "Moving the KV cache between them",
        "Sizing the ratio",
        "Tools such as NVIDIA Dynamo and llm-d",
        "When it isn't worth it"
       ]
      },
      {
       "n": "112",
       "t": "Serving across many GPUs",
       "l": "Senior",
       "s": [
        "More copies vs splitting one model",
        "Tensor, pipeline and expert parallelism",
        "Which links they need",
        "Serving Mixture of Experts",
        "One GPU fails, what happens",
        "Very large contexts"
       ]
      },
      {
       "n": "113",
       "t": "Serving engines compared",
       "l": "Senior",
       "s": [
        "VLLM, SGLang and TensorRT-LLM",
        "Triton, Ray Serve and KServe around them",
        "Llama.cpp and Ollama on a laptop",
        "Running a fair benchmark",
        "Upgrading an engine safely",
        "Managed endpoints"
       ]
      },
      {
       "n": "114",
       "t": "GPU autoscaling and Kubernetes",
       "l": "Senior",
       "s": [
        "Why cold starts take minutes",
        "Scaling on queue length, not GPU busy %",
        "Warm pools",
        "Loading weights faster",
        "Sharing one GPU",
        "Spot machines and draining",
        "Scale to zero"
       ]
      },
      {
       "n": "115",
       "t": "Load balancing for LLMs",
       "l": "Senior",
       "s": [
        "Why round robin fails when requests differ 100x",
        "Counting outstanding tokens",
        "Cache-aware routing",
        "Long streams and rolling deploys",
        "Priority lanes",
        "Keeping one tenant from starving the rest"
       ]
      },
      {
       "n": "116",
       "t": "Serving many LoRA adapters",
       "l": "Senior",
       "s": [
        "One base model, hundreds of adapters",
        "Batching different adapters together",
        "Loading and evicting",
        "Cold adapters",
        "Isolation",
        "Versions and rollback"
       ]
      }
     ]
    },
    {
     "id": "3.3",
     "title": "The LLM application stack",
     "h": [
      "B20",
      "B23"
     ],
     "topics": [
      {
       "n": "117",
       "t": "The LLM gateway",
       "l": "Core",
       "s": [
        "One door to every model",
        "Keys, access and logging",
        "Routing and failover",
        "Budgets per team",
        "Build vs buy",
        "Keeping the gateway from becoming the weak point"
       ]
      },
      {
       "n": "118",
       "t": "Token rate limits, quotas and billing",
       "l": "Senior",
       "s": [
        "Limits on requests and on tokens",
        "You don't know the output length yet, reserve then settle",
        "Fairness between tenants",
        "Priority and queueing",
        "Credits that expire",
        "A correct usage ledger"
       ]
      },
      {
       "n": "119",
       "t": "Caching LLM answers",
       "l": "Core",
       "s": [
        "Exact match",
        "Semantic caching",
        "The danger of a confident wrong hit",
        "Keys that include user, version and permissions",
        "How long to keep them",
        "Provider prompt caching is a different thing",
        "Is it worth it, the hit-rate maths"
       ]
      },
      {
       "n": "120",
       "t": "Model routing and cascades",
       "l": "Senior",
       "s": [
        "Easy questions to a small model",
        "Try cheap first, then escalate",
        "How to know the cheap answer is bad",
        "Training a router",
        "The cost maths",
        "Evaluating the router itself"
       ]
      },
      {
       "n": "121",
       "t": "Latency engineering",
       "l": "Core",
       "s": [
        "Where the seconds go",
        "Streaming and perceived speed",
        "Shorter prompts and shorter outputs",
        "Doing steps in parallel",
        "Starting work early",
        "A second request when the first is slow",
        "A latency budget per step"
       ]
      },
      {
       "n": "122",
       "t": "Cost engineering",
       "l": "Core",
       "s": [
        "Cost per task, not per token",
        "Finding the expensive 5%",
        "The levers in order (prompt, cache, model, batch, self-host)",
        "Agents that burn money",
        "Budgets and alerts",
        "Explaining unit economics"
       ]
      },
      {
       "n": "123",
       "t": "Reliability for AI features",
       "l": "Core",
       "s": [
        "Timeouts when the answer streams",
        "Retries that don't double the bill",
        "Falling back to another model",
        "A simpler answer instead of an error",
        "Provider outages",
        "Planning for changed behaviour"
       ]
      },
      {
       "n": "124",
       "t": "Backend design for AI apps",
       "l": "Core",
       "s": [
        "Async FastAPI for slow calls",
        "Streaming with SSE",
        "Background jobs for long tasks",
        "Storing conversations",
        "Cancelling and cleaning up",
        "Large file uploads",
        "Handling a client that disconnects"
       ]
      },
      {
       "n": "125",
       "t": "AI on AWS, Azure and Google Cloud",
       "l": "Core",
       "s": [
        "Hosted model services (Bedrock, Azure OpenAI, Vertex AI)",
        "Private networking and regions",
        "Roles and permissions instead of shared keys",
        "Quotas and reserved throughput",
        "Managed search and vector stores",
        "Training and hosting platforms (SageMaker and others)",
        "The same RAG app drawn on each cloud"
       ]
      },
      {
       "n": "126",
       "t": "Infrastructure as code for AI systems",
       "l": "Senior",
       "s": [
        "Why clicking in a console fails",
        "Terraform basics: plan, apply, state",
        "Modules for a model endpoint, index and queue",
        "Separate test and live environments",
        "Secrets",
        "GPU quotas and cost tags",
        "Undoing a bad change"
       ]
      }
     ]
    },
    {
     "id": "3.4",
     "title": "Fine-tuning in practice",
     "h": [
      "B9",
      "B35"
     ],
     "topics": [
      {
       "n": "127",
       "t": "When to fine-tune",
       "l": "Core",
       "s": [
        "Prompt, then RAG, then fine-tune",
        "Good reasons (format, tone, small fast model)",
        "Bad reasons (new facts)",
        "The real cost, upkeep included",
        "What you need before starting",
        "Proving it was worth it"
       ]
      },
      {
       "n": "128",
       "t": "Datasets for fine-tuning",
       "l": "Core",
       "s": [
        "How many examples",
        "The chat format",
        "Cleaning and removing duplicates",
        "Making data with a bigger model",
        "Holding out a test set",
        "Personal data and licences",
        "Balancing the cases"
       ]
      },
      {
       "n": "129",
       "t": "LoRA",
       "l": "Core",
       "s": [
        "Why most of a big update is redundant",
        "Two small matrices, A and B",
        "Rank, alpha and target layers",
        "Memory saved, worked out",
        "Merging vs keeping it separate",
        "When LoRA isn't enough"
       ]
      },
      {
       "n": "130",
       "t": "QLoRA and other light methods",
       "l": "Senior",
       "s": [
        "A 4-bit base with full-precision adapters",
        "NF4 and double quantization",
        "Fitting a 70B model on one large GPU",
        "DoRA",
        "Prompt and prefix tuning",
        "Picking a method"
       ]
      },
      {
       "n": "131",
       "t": "Running a fine-tune",
       "l": "Core",
       "s": [
        "Tools (TRL, Unsloth, Axolotl)",
        "Learning rate, epochs and batch size",
        "Reading the loss curves",
        "Forgetting old skills",
        "Checking on the task and on general ability",
        "Exporting to a server"
       ]
      },
      {
       "n": "132",
       "t": "DPO and RL fine-tuning in practice",
       "l": "Senior",
       "s": [
        "Building preference pairs",
        "DPO settings and failure signs",
        "Writing a reward function",
        "GRPO on a small model",
        "Catching reward hacking",
        "When it beats SFT"
       ]
      },
      {
       "n": "133",
       "t": "Fine-tuning embeddings and rerankers",
       "l": "Senior",
       "s": [
        "Why this is often the cheapest win in RAG",
        "Pairs from logs and synthetic questions",
        "Mining hard negatives",
        "The loss functions",
        "Measuring recall before and after",
        "Rolling out a new index"
       ]
      }
     ]
    },
    {
     "id": "3.5",
     "title": "Distributed training",
     "h": [
      "B25"
     ],
     "topics": [
      {
       "n": "134",
       "t": "Training on several GPUs",
       "l": "Senior",
       "s": [
        "Where training memory goes",
        "Data parallel (DDP) and all-reduce",
        "Gradient accumulation",
        "Recomputing to save memory (checkpointing)",
        "Mixed precision",
        "How well it scales"
       ]
      },
      {
       "n": "135",
       "t": "Splitting the model",
       "l": "Senior",
       "s": [
        "FSDP and ZeRO stages",
        "Offloading",
        "Tensor parallelism (Megatron)",
        "Pipeline parallelism and bubbles",
        "Combining all three",
        "Choosing for a 7B vs a 400B model"
       ]
      },
      {
       "n": "136",
       "t": "Running long training jobs",
       "l": "Extra",
       "s": [
        "Schedulers (Slurm, Kubernetes, Ray)",
        "Checkpoints and restarts",
        "Slow and broken GPUs",
        "Feeding data fast enough",
        "Tracking runs",
        "What a failure costs"
       ]
      }
     ]
    },
    {
     "id": "3.6",
     "title": "Safety and security",
     "h": [
      "B22"
     ],
     "topics": [
      {
       "n": "137",
       "t": "Prompt injection and jailbreaks",
       "l": "Core",
       "s": [
        "Tricking the model vs hijacking it through data",
        "Direct and indirect injection",
        "Why there is no complete fix",
        "Private data + untrusted content + a way out",
        "Layers of defence",
        "Testing your own app"
       ]
      },
      {
       "n": "138",
       "t": "Guardrails",
       "l": "Core",
       "s": [
        "Checks before and after the model",
        "Small classifiers vs LLM checks",
        "Personal-data redaction",
        "Topic and policy rules",
        "Blocking good users by mistake",
        "The latency cost",
        "Where they sit"
       ]
      },
      {
       "n": "139",
       "t": "Securing agents and tools",
       "l": "Core",
       "s": [
        "Least privilege for tools",
        "Acting as the user, not as an admin",
        "Approval for risky actions",
        "Controlling where data can go",
        "Poisoned tools and MCP servers",
        "Poisoned memory",
        "The OWASP lists for LLM and agentic apps"
       ]
      },
      {
       "n": "140",
       "t": "Privacy and data protection",
       "l": "Senior",
       "s": [
        "What reaches the provider",
        "Retention and training opt-outs",
        "Redacting logs and traces",
        "Keeping tenants apart",
        "Regional rules (India's DPDP Act, GDPR)",
        "Deleting a user's data"
       ]
      },
      {
       "n": "141",
       "t": "Red teaming and safety evals",
       "l": "Senior",
       "s": [
        "Building an attack set",
        "Automated attackers",
        "Harmful answers vs needless refusals",
        "Fairness checks",
        "Safety as a release gate",
        "What to do with findings"
       ]
      },
      {
       "n": "142",
       "t": "Responsible AI and regulation",
       "l": "Extra",
       "s": [
        "Risk levels in the EU AI Act",
        "The NIST AI risk framework",
        "Model and system cards",
        "Telling users it's AI",
        "Copyright questions",
        "What an engineer has to produce"
       ]
      }
     ]
    },
    {
     "id": "3.7",
     "title": "Running it every day (LLMOps)",
     "h": [
      "B21"
     ],
     "topics": [
      {
       "n": "143",
       "t": "Tracing LLM apps",
       "l": "Core",
       "s": [
        "One request, twenty steps",
        "What to record on each step",
        "OpenTelemetry's GenAI conventions",
        "LangSmith, Langfuse and Phoenix",
        "Sampling and cost",
        "Private data in traces",
        "From a trace to an eval case"
       ]
      },
      {
       "n": "144",
       "t": "Monitoring quality in production",
       "l": "Core",
       "s": [
        "Speed, errors, tokens and cost",
        "Judging a sample of live answers",
        "Spotting a new kind of question",
        "Alerts that aren't noise",
        "When the provider's model changes",
        "A dashboard for the team"
       ]
      },
      {
       "n": "145",
       "t": "CI/CD for AI",
       "l": "Senior",
       "s": [
        "Versioning prompts, models, data and indexes together",
        "Tests, then evals, then canary",
        "Feature flags for models",
        "Rolling back a bad index",
        "Reproducing last month's answer"
       ]
      },
      {
       "n": "146",
       "t": "Migrating to a new model or prompt",
       "l": "Senior",
       "s": [
        "Why a \"better\" model can break your app",
        "A baseline before you touch anything",
        "Prompts that need rewriting",
        "Running old and new side by side",
        "Moving traffic in steps",
        "Retirement deadlines",
        "The story to tell in an interview"
       ]
      },
      {
       "n": "147",
       "t": "The data flywheel",
       "l": "Senior",
       "s": [
        "From feedback to labels to better evals",
        "Choosing what to label",
        "Review queues",
        "Fixing the prompt, retrieval or model",
        "Feedback loops that go wrong",
        "Why this is the moat"
       ]
      },
      {
       "n": "148",
       "t": "AI incidents",
       "l": "Senior",
       "s": [
        "Bad answers, leaked data and cost spikes",
        "The kill switch",
        "Finding which change caused it",
        "Telling users",
        "The post-mortem",
        "Turning every incident into an eval"
       ]
      }
     ]
    },
    {
     "id": "3.8",
     "title": "Classic ML in production",
     "h": [
      "B18"
     ],
     "topics": [
      {
       "n": "149",
       "t": "Experiment tracking and model registry",
       "l": "Senior",
       "s": [
        "Recording code, data and settings",
        "MLflow and Weights & Biases",
        "The registry and its stages",
        "Tracing a prediction back to its data",
        "Approval before production"
       ]
      },
      {
       "n": "150",
       "t": "Feature stores and training-serving skew",
       "l": "Senior",
       "s": [
        "The same feature computed two ways",
        "Offline and online stores",
        "Point-in-time joins",
        "Freshness",
        "When you don't need one"
       ]
      },
      {
       "n": "151",
       "t": "Drift and retraining",
       "l": "Senior",
       "s": [
        "The inputs changed vs the rules changed",
        "Measuring drift (PSI, KS test)",
        "Labels that arrive late",
        "When to retrain",
        "Automatic retraining with a safety check"
       ]
      },
      {
       "n": "152",
       "t": "Deploying classic models",
       "l": "Senior",
       "s": [
        "Batch, real-time and streaming predictions",
        "ONNX and compiled models",
        "Shadow, canary and champion-challenger",
        "Latency budgets",
        "Falling back to rules"
       ]
      },
      {
       "n": "153",
       "t": "Data pipelines for AI",
       "l": "Senior",
       "s": [
        "Orchestrators (Airflow, Dagster)",
        "Spark and Ray",
        "Data quality checks",
        "Versioned datasets",
        "Labelling pipelines",
        "Backfills"
       ]
      },
      {
       "n": "154",
       "t": "Recommendation and ranking",
       "l": "Senior",
       "s": [
        "Collaborative filtering",
        "Two-tower retrieval",
        "Candidates, ranking, re-ranking",
        "New users and new items",
        "Feedback loops",
        "Offline vs online metrics",
        "LLMs in recommenders"
       ]
      }
     ]
    },
    {
     "id": "3.9",
     "title": "Working at senior level",
     "h": [
      "B41"
     ],
     "topics": [
      {
       "n": "155",
       "t": "From a vague request to an AI feature",
       "l": "Core",
       "s": [
        "Finding the real problem behind \"add AI\"",
        "Who uses it and what an error costs",
        "Success metrics agreed first",
        "A cheap test before a big build",
        "Saying no to a bad idea",
        "Pilot to production"
       ]
      },
      {
       "n": "156",
       "t": "Writing AI design docs",
       "l": "Core",
       "s": [
        "The one-page problem and goal",
        "Options with trade-offs",
        "Quality bar and eval plan",
        "Risks, safety and cost",
        "Rollout and rollback",
        "Handling review comments",
        "A full example"
       ]
      },
      {
       "n": "157",
       "t": "Planning work with uncertain results",
       "l": "Senior",
       "s": [
        "Why AI estimates slip",
        "Time-boxed experiments",
        "The risky part first",
        "Stop rules",
        "Showing progress when accuracy is stuck",
        "Explaining odds to managers"
       ]
      },
      {
       "n": "158",
       "t": "Leading and mentoring an AI team",
       "l": "Senior",
       "s": [
        "Setting technical direction",
        "Reviewing prompts, evals and generated code",
        "Shared standards and tools",
        "Growing junior engineers",
        "On-call for AI systems",
        "Influence without authority"
       ]
      },
      {
       "n": "159",
       "t": "Customer-facing AI work (forward-deployed)",
       "l": "Senior",
       "s": [
        "Discovery questions",
        "A demo that is honest",
        "Connecting to a customer’s messy systems",
        "Security reviews",
        "Handing over and training users",
        "Turning one customer’s fix into product",
        "How this interview differs"
       ]
      }
     ]
    },
    {
     "id": "3.10",
     "title": "The AI design interview",
     "h": [
      "B42"
     ],
     "topics": [
      {
       "n": "160",
       "t": "How to run an AI system design interview",
       "l": "Core",
       "s": [
        "Users, task and what a wrong answer costs",
        "The quality bar and metrics first",
        "The simplest baseline",
        "Data and context",
        "Model and architecture",
        "Evals, safety and cost",
        "Scaling and failure",
        "How to use 45 minutes"
       ]
      },
      {
       "n": "161",
       "t": "AI trade-offs",
       "l": "Core",
       "s": [
        "Quality vs latency vs cost",
        "Prompt vs RAG vs fine-tune",
        "Build vs buy vs self-host",
        "One agent vs many",
        "Automate vs assist",
        "\"it depends, because…\" with a number"
       ]
      }
     ]
    }
   ]
  },
  {
   "id": "volume-4",
   "name": "Volume 4",
   "title": "AI system design case studies",
   "range": "Case studies A1–A33",
   "modules": [
    {
     "id": "4.1",
     "title": "AI products",
     "topics": [
      {
       "n": "A1",
       "t": "ChatGPT-style assistant at scale",
       "l": "Core",
       "s": [
        "Token estimates and GPU fleet size",
        "Gateway, streaming and stop button",
        "Conversation storage and long chats",
        "Prefix caching",
        "Free vs paid priority",
        "Overload behaviour"
       ]
      },
      {
       "n": "A2",
       "t": "Enterprise search over 50M private PDFs",
       "l": "Core",
       "s": [
        "Parsing and OCR at scale",
        "Chunking and hybrid search",
        "Per-document permissions",
        "Sharding the index",
        "Citations and refusals",
        "Keeping it fresh",
        "Eval plan"
       ]
      },
      {
       "n": "A3",
       "t": "Customer-support agent with human handoff",
       "l": "Core",
       "s": [
        "Resolution rate as the goal",
        "Knowledge plus order tools",
        "Refunds and approval limits",
        "When to hand over, and with what summary",
        "Injection through tickets",
        "Evals with simulated customers"
       ]
      },
      {
       "n": "A4",
       "t": "AI search engine with citations",
       "l": "Core",
       "s": [
        "Live web search and crawling",
        "Picking and reading pages",
        "Parallel fetch in a latency budget",
        "Checking claims",
        "Follow-up questions",
        "Caching fresh news",
        "Publishers and trust"
       ]
      },
      {
       "n": "A5",
       "t": "Code autocomplete (Copilot-style)",
       "l": "Senior",
       "s": [
        "A few hundred milliseconds per suggestion",
        "Fill-in-the-middle",
        "Choosing context from open files",
        "Cancelling stale requests",
        "Acceptance rate as the metric",
        "Private code"
       ]
      },
      {
       "n": "A6",
       "t": "Autonomous coding agent",
       "l": "Core",
       "s": [
        "Task to plan to pull request",
        "Repo search and context",
        "Sandboxed runs",
        "Test, read, fix loop",
        "Resuming after a crash",
        "Cost per task",
        "Evaluation on real issues"
       ]
      },
      {
       "n": "A7",
       "t": "Real-time voice assistant",
       "l": "Senior",
       "s": [
        "A one-second budget split by stage",
        "Turn-taking and interruptions",
        "Streaming at every stage",
        "Tools while talking",
        "Regional deployment",
        "Fallback to text or a person"
       ]
      },
      {
       "n": "A8",
       "t": "Insurance-claims agent",
       "l": "Senior",
       "s": [
        "Reading forms and photos",
        "Policy lookup with RAG",
        "Rules vs model decisions",
        "A person on every denial",
        "Token budget per claim",
        "Audit trail",
        "Fairness checks"
       ]
      },
      {
       "n": "A9",
       "t": "Document extraction pipeline (invoices, contracts)",
       "l": "Core",
       "s": [
        "Millions of pages a day in batch",
        "Vision model vs OCR",
        "Schemas and confidence",
        "Review queue",
        "Duplicates and retries",
        "Cost per page",
        "Adding a new document type"
       ]
      },
      {
       "n": "A10",
       "t": "Analytics assistant (ask your data)",
       "l": "Senior",
       "s": [
        "Finding tables among thousands",
        "Business definitions",
        "Safe query execution",
        "Showing the SQL and the source",
        "Clarifying questions",
        "Cost limits",
        "Testing with known answers"
       ]
      },
      {
       "n": "A11",
       "t": "Deep-research agent",
       "l": "Senior",
       "s": [
        "Planning and parallel searches",
        "Workers with separate contexts",
        "Judging sources",
        "When to stop",
        "Long-running jobs",
        "Citations that hold up",
        "Cost per report"
       ]
      },
      {
       "n": "A12",
       "t": "Personal assistant with memory (email, calendar)",
       "l": "Senior",
       "s": [
        "Connecting accounts safely",
        "What to remember",
        "Drafting vs sending",
        "Injection through email",
        "Background jobs",
        "Forgetting on request"
       ]
      },
      {
       "n": "A13",
       "t": "Meeting notes and summaries",
       "l": "Extra",
       "s": [
        "Live or after the call",
        "Who said what",
        "Long transcripts",
        "Action items with owners",
        "Private meetings",
        "Measuring a good summary"
       ]
      },
      {
       "n": "A14",
       "t": "Content moderation with LLMs",
       "l": "Senior",
       "s": [
        "Cheap filter, then a strong model",
        "Policies that change weekly",
        "Images and mixed languages",
        "Appeals",
        "Reviewers' wellbeing",
        "Missed harm vs wrongly removed posts"
       ]
      },
      {
       "n": "A15",
       "t": "Multi-agent collaboration system",
       "l": "Senior",
       "s": [
        "Planner, workers and a checker",
        "Queues between agents",
        "Shared memory",
        "Stuck agents and retries",
        "One trace across all of them",
        "Proving it beats one agent"
       ]
      },
      {
       "n": "A16",
       "t": "Text-to-image service",
       "l": "Extra",
       "s": [
        "Job queue vs waiting",
        "GPU batching by size",
        "Many styles (LoRA)",
        "Safety checks on prompt and picture",
        "Storage and delivery",
        "Previews",
        "Credits"
       ]
      }
     ]
    },
    {
     "id": "4.2",
     "title": "AI platforms and infrastructure",
     "topics": [
      {
       "n": "A17",
       "t": "LLM inference service",
       "l": "Core",
       "s": [
        "One GPU with 100 waiting users",
        "The batching scheduler",
        "KV memory limits",
        "Streaming results",
        "Scaling to many GPUs",
        "Admission control",
        "Metrics to autoscale on"
       ]
      },
      {
       "n": "A18",
       "t": "Company-wide LLM gateway",
       "l": "Core",
       "s": [
        "One API for every provider",
        "Keys, quotas and budgets",
        "Failover",
        "Caching",
        "Logging without leaking data",
        "Policy checks",
        "Surviving its own outage"
       ]
      },
      {
       "n": "A19",
       "t": "Usage metering and GPU credits",
       "l": "Senior",
       "s": [
        "Counting tokens exactly once",
        "Grants that expire",
        "Reserve and settle",
        "Late and out-of-order events",
        "Showing the balance live",
        "Fixing mistakes",
        "Billing audits"
       ]
      },
      {
       "n": "A20",
       "t": "LLM playground",
       "l": "Senior",
       "s": [
        "Prompt, model and settings in one screen",
        "Streaming side by side",
        "Saving and sharing versions",
        "Stopping abuse",
        "History",
        "From playground to code"
       ]
      },
      {
       "n": "A21",
       "t": "Eval and monitoring platform",
       "l": "Senior",
       "s": [
        "Datasets and versions",
        "Running thousands of evals",
        "Judges and human labels",
        "Comparing runs",
        "Live sampling",
        "Gating a release",
        "Tenants"
       ]
      },
      {
       "n": "A22",
       "t": "Agent platform for many customers",
       "l": "Senior",
       "s": [
        "Sandboxes that start fast",
        "Durable state",
        "Secrets and permissions per tool",
        "Pausing for people",
        "Tracing and replay",
        "Limits per tenant",
        "Pricing"
       ]
      },
      {
       "n": "A23",
       "t": "Guardrail and PII proxy",
       "l": "Senior",
       "s": [
        "Checking input and streamed output",
        "Redact and restore",
        "Policies per team",
        "Added latency under 100 ms",
        "Fail open or closed",
        "Measuring misses"
       ]
      },
      {
       "n": "A24",
       "t": "Fine-tuning service with many LoRA adapters",
       "l": "Senior",
       "s": [
        "Upload, check, train, test, deploy",
        "Scheduling jobs on shared GPUs",
        "Adapters on one base model",
        "Isolation",
        "Bad data and failed jobs",
        "Pricing"
       ]
      },
      {
       "n": "A25",
       "t": "Vector database",
       "l": "Senior",
       "s": [
        "Building and updating the index",
        "Sharding and fan-out",
        "Filters",
        "Replicas and consistency",
        "Memory vs disk",
        "Many small tenants",
        "Rebuilding without downtime"
       ]
      },
      {
       "n": "A26",
       "t": "LLM training cluster",
       "l": "Extra",
       "s": [
        "Thousands of GPUs and one job",
        "Network layout",
        "Data loading",
        "Checkpoints",
        "Finding failed nodes",
        "Scheduling",
        "Cost of idle time"
       ]
      }
     ]
    },
    {
     "id": "4.3",
     "title": "Classic ML systems",
     "topics": [
      {
       "n": "A27",
       "t": "Video recommendations (YouTube)",
       "l": "Senior",
       "s": [
        "Two-tower candidates",
        "Ranking for several goals",
        "New users and new videos",
        "Fresh features",
        "Feedback loops",
        "Exploration",
        "A/B tests"
       ]
      },
      {
       "n": "A28",
       "t": "Real-time fraud detection",
       "l": "Senior",
       "s": [
        "Decision in about 100 ms",
        "Streaming features (Kafka, Flink)",
        "Very few fraud cases",
        "Rules plus model",
        "Delayed labels",
        "Reviewers",
        "Attackers who adapt"
       ]
      },
      {
       "n": "A29",
       "t": "Ad click prediction",
       "l": "Senior",
       "s": [
        "Billions of sparse features",
        "Feature hashing",
        "Calibration",
        "Online learning",
        "Delayed clicks",
        "Serving in milliseconds",
        "Offline vs online gap"
       ]
      },
      {
       "n": "A30",
       "t": "E-commerce search ranking",
       "l": "Senior",
       "s": [
        "Keyword plus vector retrieval",
        "Learning to rank from clicks",
        "Click bias",
        "Spelling and mixed languages",
        "Personal ranking",
        "Sponsored results",
        "Stock and price freshness"
       ]
      },
      {
       "n": "A31",
       "t": "Visual search (Pinterest Lens)",
       "l": "Extra",
       "s": [
        "Finding the object in the photo",
        "Image embeddings",
        "ANN over billions",
        "Near-duplicates",
        "Combining text and image",
        "Re-embedding everything"
       ]
      },
      {
       "n": "A32",
       "t": "Self-driving data pipeline",
       "l": "Extra",
       "s": [
        "Petabytes from the fleet",
        "Picking the useful clips",
        "Automatic labelling",
        "Training on many machines",
        "Simulation tests",
        "Tracing a model to its data"
       ]
      },
      {
       "n": "A33",
       "t": "Finale: live threat detection",
       "l": "Senior",
       "s": [
        "An unseen problem that mixes streams, LLMs and graph data",
        "Scoping it in five minutes",
        "Cheap filters before the LLM",
        "Attack graphs",
        "Analysts in the loop",
        "Proving it works"
       ]
      }
     ]
    }
   ]
  },
  {
   "id": "volume-5",
   "name": "Volume 5",
   "title": "Build it yourself",
   "range": "Builds B1–B42",
   "modules": [
    {
     "id": "5.1",
     "title": "Code it from scratch",
     "topics": [
      {
       "n": "B1",
       "t": "Autograd engine (micrograd)",
       "l": "Core",
       "s": [
        "Value objects and the graph",
        "Add, multiply and tanh with gradients",
        "Backward in the right order",
        "Train a tiny network",
        "Test against PyTorch"
       ]
      },
      {
       "n": "B2",
       "t": "Classic ML in NumPy",
       "l": "Core",
       "s": [
        "Logistic regression with gradient descent",
        "K-means",
        "K-nearest neighbours",
        "Softmax and cross-entropy that don't overflow",
        "Precision, recall and AUC"
       ]
      },
      {
       "n": "B3",
       "t": "BPE tokenizer",
       "l": "Core",
       "s": [
        "Count pairs and merge",
        "Encode new text",
        "Decode bytes safely",
        "Special tokens",
        "Make it faster"
       ]
      },
      {
       "n": "B4",
       "t": "Multi-head attention",
       "l": "Core",
       "s": [
        "Scaled dot product with a causal mask",
        "Split and join heads",
        "No nn.MultiheadAttention",
        "Shape checks",
        "Common mistakes"
       ]
      },
      {
       "n": "B5",
       "t": "Grouped-query attention with a KV cache",
       "l": "Core",
       "s": [
        "Fewer key and value heads",
        "Adding to the cache",
        "Positions with a cache",
        "Test that cached and uncached outputs match",
        "Batch with different lengths"
       ]
      },
      {
       "n": "B6",
       "t": "A small GPT, trained",
       "l": "Core",
       "s": [
        "Data batches",
        "The full model in about 200 lines",
        "Train on a small text",
        "Generate",
        "What to scale next"
       ]
      },
      {
       "n": "B7",
       "t": "Fix a broken transformer",
       "l": "Core",
       "s": [
        "Five planted bugs",
        "Wrong mask, wrong axis, missing scaling, shifted labels, train vs eval mode",
        "How to hunt calmly",
        "The loss value you should see at step 0"
       ]
      },
      {
       "n": "B8",
       "t": "Sampling and beam search",
       "l": "Core",
       "s": [
        "Temperature, top-k, top-p",
        "Beam search with length penalty",
        "Repetition penalty",
        "Speculative decoding in miniature"
       ]
      },
      {
       "n": "B9",
       "t": "LoRA layer",
       "l": "Senior",
       "s": [
        "Wrap a linear layer",
        "Freeze the base",
        "Train it",
        "Merge the weights",
        "Check both give the same answer"
       ]
      },
      {
       "n": "B10",
       "t": "BM25 and hybrid search",
       "l": "Core",
       "s": [
        "Inverted index",
        "BM25 scoring",
        "Cosine search in NumPy",
        "Reciprocal rank fusion",
        "Recall@k on a small set"
       ]
      },
      {
       "n": "B11",
       "t": "Mini vector index",
       "l": "Senior",
       "s": [
        "IVF with k-means",
        "A simple HNSW",
        "Recall vs speed chart",
        "Adding and deleting"
       ]
      },
      {
       "n": "B12",
       "t": "RAG with no framework",
       "l": "Core",
       "s": [
        "Load, chunk, embed, search, rerank",
        "Prompt with sources",
        "Citations",
        "An eval of 30 questions"
       ]
      },
      {
       "n": "B13",
       "t": "Agent loop with no framework",
       "l": "Core",
       "s": [
        "The while loop",
        "Tool registry and schema checks",
        "Errors sent back to the model",
        "Step and cost limits",
        "Saving and resuming",
        "A trace"
       ]
      },
      {
       "n": "B14",
       "t": "MCP server and an agent skill",
       "l": "Core",
       "s": [
        "Two tools and one resource",
        "Run it locally, then over HTTP",
        "Login",
        "Tests",
        "Connect it to a real client",
        "Package a repeatable job as an agent skill"
       ]
      },
      {
       "n": "B15",
       "t": "Async LLM client",
       "l": "Core",
       "s": [
        "Concurrency limit",
        "Timeouts",
        "Retries with backoff and jitter",
        "Streaming",
        "Cancelling",
        "Tests with a fake server"
       ]
      },
      {
       "n": "B16",
       "t": "Dynamic batching server",
       "l": "Senior",
       "s": [
        "A queue with a maximum size and a maximum wait",
        "One worker for the GPU",
        "Giving each caller the right result",
        "One bad request in a batch",
        "Measuring the gain"
       ]
      },
      {
       "n": "B17",
       "t": "Eval harness with an LLM judge",
       "l": "Core",
       "s": [
        "Dataset file",
        "Run with caching",
        "Code checks and a judge",
        "Confidence interval",
        "Compare two versions",
        "Fail the build"
       ]
      }
     ]
    },
    {
     "id": "5.2",
     "title": "Small systems, run for real",
     "topics": [
      {
       "n": "B18",
       "t": "Classic ML project end to end",
       "l": "Senior",
       "s": [
        "Tabular data with messy columns",
        "Baseline, then boosting",
        "Tracked runs in MLflow",
        "An API for predictions",
        "A drift check",
        "Explaining one prediction"
       ]
      },
      {
       "n": "B19",
       "t": "Serve and load-test an open model",
       "l": "Core",
       "s": [
        "Run a small model with vLLM",
        "Measure first-token and per-token time",
        "Change batch size and quantization",
        "Find the breaking point",
        "Work out cost per million tokens"
       ]
      },
      {
       "n": "B20",
       "t": "Mini LLM gateway",
       "l": "Core",
       "s": [
        "One API over two providers",
        "Fallback on failure",
        "Token budget per user",
        "Exact-match cache",
        "Cost log per request"
       ]
      },
      {
       "n": "B21",
       "t": "Trace and monitor an LLM app",
       "l": "Core",
       "s": [
        "Spans for each step",
        "Tokens, cost and time",
        "Judge a sample of answers",
        "One useful alert",
        "Turn a bad trace into an eval case"
       ]
      },
      {
       "n": "B22",
       "t": "Attack and defend your own agent",
       "l": "Core",
       "s": [
        "Hide an instruction in a document",
        "Steal data through a tool",
        "Add least privilege, approval and output checks",
        "Attack again",
        "Report what still gets through"
       ]
      },
      {
       "n": "B23",
       "t": "Deploy an LLM app to the cloud",
       "l": "Core",
       "s": [
        "Container, secrets and roles",
        "Terraform for the whole stack",
        "Evals in the pipeline",
        "Canary release",
        "Tear it all down"
       ]
      },
      {
       "n": "B24",
       "t": "Voice or document-vision mini app",
       "l": "Extra",
       "s": [
        "Speech in, answer out, or a photo to JSON",
        "Measure delay or accuracy",
        "Handle noise and bad scans",
        "Compare two models"
       ]
      },
      {
       "n": "B25",
       "t": "Train on more than one GPU",
       "l": "Extra",
       "s": [
        "The same small model with DDP",
        "Then FSDP",
        "Measure the speed-up",
        "Save, kill and resume a run"
       ]
      }
     ]
    },
    {
     "id": "5.3",
     "title": "Coding rounds",
     "topics": [
      {
       "n": "B26",
       "t": "Practical coding rounds",
       "l": "Core",
       "s": [
        "Key-value store with transactions",
        "Credit ledger with expiring grants",
        "LRU cache",
        "Finding duplicate files",
        "Spreadsheet cycles",
        "An image pipeline driven by instruction files"
       ]
      },
      {
       "n": "B27",
       "t": "SQL and data cleaning round",
       "l": "Core",
       "s": [
        "Joins, grouping and window functions",
        "Pulling a dataset from a demo database",
        "Cleaning it in pandas",
        "Removing duplicates and leakage",
        "Explaining each choice"
       ]
      },
      {
       "n": "B28",
       "t": "Data structures and algorithms patterns",
       "l": "Core",
       "s": [
        "Hash maps, two pointers and sliding windows",
        "Stacks, queues and heaps",
        "Trees and graphs",
        "Binary search",
        "Dynamic programming basics",
        "Intervals and scheduling",
        "Talking while coding"
       ]
      }
     ]
    },
    {
     "id": "5.4",
     "title": "Engineering skills for AI work",
     "topics": [
      {
       "n": "B29",
       "t": "Async Python for AI",
       "l": "Core",
       "s": [
        "Async and await on slow calls",
        "Gather, semaphores and task groups",
        "Streams",
        "Cancelling",
        "Mixing in blocking code",
        "Common deadlocks"
       ]
      },
      {
       "n": "B30",
       "t": "Typed, tested AI code",
       "l": "Core",
       "s": [
        "Type hints and Pydantic",
        "Testing code that calls a model",
        "Recorded responses",
        "What to unit test and what to eval",
        "Clean project layout"
       ]
      },
      {
       "n": "B31",
       "t": "TypeScript for AI features",
       "l": "Senior",
       "s": [
        "Just enough TypeScript",
        "Calling a streaming API",
        "A chat screen in React",
        "Showing tool steps",
        "Schemas shared with the backend"
       ]
      },
      {
       "n": "B32",
       "t": "Working well with AI coding tools",
       "l": "Core",
       "s": [
        "Giving good context",
        "Small steps with tests",
        "Reviewing generated code",
        "Interview rounds that allow AI tools",
        "What not to hand over"
       ]
      }
     ]
    },
    {
     "id": "5.5",
     "title": "Portfolio projects",
     "topics": [
      {
       "n": "B33",
       "t": "Project 1: production RAG",
       "l": "Core",
       "s": [
        "A real document set",
        "Hybrid search and reranking",
        "Citations",
        "An eval report",
        "Deployed with tracing",
        "The write-up"
       ]
      },
      {
       "n": "B34",
       "t": "Project 2: agent with guardrails",
       "l": "Core",
       "s": [
        "A useful multi-step job, built in LangGraph",
        "Tools through MCP",
        "Approval and limits",
        "Cost and latency per task",
        "Agent evals",
        "The write-up"
       ]
      },
      {
       "n": "B35",
       "t": "Project 3: fine-tune and serve a model",
       "l": "Senior",
       "s": [
        "A narrow task and a baseline",
        "LoRA or QLoRA",
        "Quantize and serve with vLLM",
        "A load test",
        "Quality, speed and cost before and after",
        "The write-up"
       ]
      },
      {
       "n": "B36",
       "t": "Project 4: an open-source contribution",
       "l": "Extra",
       "s": [
        "Choosing a repo",
        "First small fix",
        "A feature with a design note",
        "Working with maintainers",
        "Showing it on a CV"
       ]
      }
     ]
    },
    {
     "id": "5.6",
     "title": "Interview practice",
     "topics": [
      {
       "n": "B37",
       "t": "The interview rounds",
       "l": "Core",
       "s": [
        "What labs, Big Tech and startups ask",
        "Screens, coding, ML depth, design, project and values rounds",
        "What \"senior\" means in each",
        "Forward-deployed roles"
       ]
      },
      {
       "n": "B38",
       "t": "Concept drills",
       "l": "Core",
       "s": [
        "100 rapid questions across Volumes 1 to 3",
        "30-second and 2-minute answers",
        "Numbers to know by heart",
        "\"explain it to a product manager\""
       ]
      },
      {
       "n": "B39",
       "t": "Project deep dive",
       "l": "Core",
       "s": [
        "Picking the project",
        "Problem, options, decision, result",
        "Numbers you must know",
        "What failed",
        "Defending choices under questions"
       ]
      },
      {
       "n": "B40",
       "t": "Take-home and live builds",
       "l": "Senior",
       "s": [
        "Scoping four hours",
        "Evals included",
        "The README they read first",
        "Presenting it",
        "Common reasons for rejection"
       ]
      },
      {
       "n": "B41",
       "t": "Behavioural stories for senior roles",
       "l": "Core",
       "s": [
        "Ownership, conflict, failure and influence",
        "Being wrong and changing your mind",
        "Why this company",
        "AI safety and values questions",
        "Eight stories that cover everything"
       ]
      },
      {
       "n": "B42",
       "t": "Full mock interviews",
       "l": "Core",
       "s": [
        "A design mock with a scorecard",
        "A from-scratch coding mock",
        "A debugging mock",
        "A project mock",
        "Tracking weak spots"
       ]
      }
     ]
    }
   ]
  }
 ],
 "pages": {
  "1": "pages/01-vectors-matrices-and-tensors.html",
  "2": "pages/02-matrix-structure-rank-eigenvectors-and-svd.html",
  "3": "pages/03-derivatives-and-the-chain-rule.html",
  "4": "pages/04-probability-and-information.html",
  "5": "pages/05-statistics-for-experiments.html",
  "6": "pages/06-what-learning-from-data-means.html",
  "7": "pages/07-preparing-messy-data-and-features.html",
  "8": "pages/08-loss-functions-and-gradient-descent.html",
  "9": "pages/09-overfitting-bias-and-variance.html",
  "10": "pages/10-evaluation-metrics.html",
  "11": "pages/11-tuning-and-choosing-a-model.html",
  "12": "pages/12-linear-and-logistic-regression.html",
  "13": "pages/13-trees-forests-and-gradient-boosting.html",
  "14": "pages/14-naive-bayes-and-support-vector-machines.html",
  "15": "pages/15-explaining-a-prediction.html",
  "16": "pages/16-clustering-neighbours-and-dimensionality-reduction.html",
  "17": "pages/17-classic-text-processing-nlp.html",
  "18": "pages/18-neurons-layers-and-activations.html",
  "19": "pages/19-backpropagation.html",
  "20": "pages/20-optimisers-and-learning-rate-schedules.html",
  "21": "pages/21-making-deep-networks-trainable.html",
  "22": "pages/22-debugging-a-training-run.html",
  "23": "pages/23-pytorch-in-practice.html",
  "24": "pages/24-convolutional-networks-and-computer-vision-basics.html",
  "25": "pages/25-sequence-models-before-transformers.html",
  "26": "pages/26-tokenization.html",
  "27": "pages/27-embeddings.html",
  "28": "pages/28-self-attention.html",
  "29": "pages/29-multi-head-attention-and-its-cheaper-versions.html",
  "30": "pages/30-positional-information.html",
  "31": "pages/31-the-full-transformer-block.html",
  "32": "pages/32-long-context.html",
  "33": "pages/33-mixture-of-experts.html",
  "34": "pages/34-beyond-the-transformer.html",
  "35": "pages/35-from-scores-to-text.html",
  "36": "pages/36-the-kv-cache.html",
  "37": "pages/37-constrained-decoding.html",
  "38": "pages/38-reasoning-models.html",
  "39": "pages/39-why-models-hallucinate.html",
  "40": "pages/40-pretraining-data.html",
  "41": "pages/41-pretraining-and-scaling-laws.html",
  "42": "pages/42-instruction-tuning-sft.html",
  "43": "pages/43-preference-tuning.html",
  "44": "pages/44-rl-for-reasoning-and-agents.html",
  "45": "pages/45-distillation-and-small-models.html",
  "46": "pages/46-benchmarks-and-model-cards.html",
  "47": "pages/47-how-to-read-an-ai-paper.html",
  "48": "pages/48-model-apis.html",
  "49": "pages/49-choosing-a-model.html",
  "50": "pages/50-prompt-engineering.html",
  "51": "pages/51-structured-outputs.html",
  "52": "pages/52-context-engineering.html",
  "53": "pages/53-prompt-versioning-and-optimisation.html",
  "54": "pages/54-product-patterns-for-ai-features.html",
  "55": "pages/55-embedding-models.html",
  "56": "pages/56-similarity-search.html",
  "57": "pages/57-vector-index-internals.html",
  "58": "pages/58-vector-databases.html",
  "59": "pages/59-rag-end-to-end.html",
  "60": "pages/60-document-parsing-and-ingestion.html",
  "61": "pages/61-chunking.html",
  "62": "pages/62-keyword-and-hybrid-search.html",
  "63": "pages/63-reranking.html",
  "64": "pages/64-query-understanding.html",
  "65": "pages/65-grounded-answers-and-citations.html",
  "66": "pages/66-agentic-rag.html",
  "67": "pages/67-graphrag-and-knowledge-graphs.html",
  "68": "pages/68-questions-over-databases.html",
  "69": "pages/69-multimodal-rag.html",
  "70": "pages/70-permissions-freshness-deletion.html",
  "71": "pages/71-rag-vs-long-context-vs-fine-tuning.html",
  "72": "pages/72-debugging-a-rag-system.html",
  "73": "pages/73-what-an-agent-is.html",
  "74": "pages/74-workflow-patterns.html",
  "75": "pages/75-tool-calling.html",
  "76": "pages/76-mcp.html",
  "77": "pages/77-agent-state-and-langgraph.html",
  "78": "pages/78-agent-frameworks-compared.html",
  "79": "pages/79-agent-memory.html",
  "80": "pages/80-planning-and-reflection.html",
  "81": "pages/81-multi-agent-systems.html",
  "82": "pages/82-the-agent-harness.html",
  "83": "pages/83-durable-execution.html",
  "84": "pages/84-human-in-the-loop.html",
  "85": "pages/85-sandboxing-and-code-execution.html",
  "86": "pages/86-browser-and-computer-use-agents.html",
  "87": "pages/87-coding-agents.html",
  "88": "pages/88-making-agents-reliable.html",
  "89": "pages/89-why-evals-come-first.html",
  "90": "pages/90-building-an-eval-dataset.html",
  "91": "pages/91-scoring-generated-text.html",
  "92": "pages/92-llm-as-a-judge.html",
  "93": "pages/93-retrieval-and-rag-metrics.html",
  "94": "pages/94-agent-evals.html",
  "95": "pages/95-statistics-for-evals.html",
  "96": "pages/96-release-gates.html",
  "97": "pages/97-online-evaluation-and-ab-tests.html",
  "98": "pages/98-vision-language-models.html",
  "99": "pages/99-speech-to-text-and-text-to-speech.html",
  "100": "pages/100-real-time-voice-agents.html",
  "101": "pages/101-image-and-video-generation.html",
  "102": "pages/102-how-a-gpu-works.html",
  "103": "pages/103-memory-maths.html",
  "104": "pages/104-measuring-speed.html",
  "105": "pages/105-capacity-and-cost-planning.html",
  "106": "pages/106-batching.html",
  "107": "pages/107-pagedattention-and-vllm.html",
  "108": "pages/108-prefix-caching.html",
  "109": "pages/109-quantization.html",
  "110": "pages/110-speculative-decoding.html",
  "111": "pages/111-splitting-prefill-and-decode.html",
  "112": "pages/112-serving-across-many-gpus.html",
  "113": "pages/113-serving-engines-compared.html",
  "114": "pages/114-gpu-autoscaling-and-kubernetes.html",
  "115": "pages/115-load-balancing-for-llms.html",
  "116": "pages/116-serving-many-lora-adapters.html",
  "117": "pages/117-the-llm-gateway.html",
  "118": "pages/118-token-rate-limits-quotas-and-billing.html",
  "119": "pages/119-caching-llm-answers.html",
  "120": "pages/120-model-routing-and-cascades.html",
  "121": "pages/121-latency-engineering.html",
  "122": "pages/122-cost-engineering.html",
  "123": "pages/123-reliability-for-ai-features.html",
  "124": "pages/124-backend-design-for-ai-apps.html",
  "125": "pages/125-ai-on-aws-azure-and-google-cloud.html",
  "126": "pages/126-infrastructure-as-code.html",
  "127": "pages/127-when-to-fine-tune.html",
  "128": "pages/128-datasets-for-fine-tuning.html",
  "129": "pages/129-lora.html",
  "130": "pages/130-qlora-and-its-cousins.html",
  "131": "pages/131-running-a-fine-tune.html",
  "132": "pages/132-dpo-and-rl-fine-tuning-in-practice.html",
  "133": "pages/133-fine-tuning-embeddings-and-rerankers.html",
  "134": "pages/134-training-on-several-gpus.html",
  "135": "pages/135-splitting-the-model.html",
  "136": "pages/136-long-training-jobs.html",
  "137": "pages/137-prompt-injection.html",
  "138": "pages/138-guardrails.html",
  "139": "pages/139-securing-agents-and-tools.html",
  "140": "pages/140-privacy-and-data-protection.html",
  "141": "pages/141-red-teaming-and-safety-testing.html",
  "142": "pages/142-responsible-ai-and-regulation.html",
  "143": "pages/143-tracing-llm-apps.html",
  "144": "pages/144-monitoring-quality-in-production.html",
  "145": "pages/145-ci-cd-for-ai.html",
  "146": "pages/146-migrating-to-a-new-model.html",
  "147": "pages/147-the-data-flywheel.html",
  "148": "pages/148-ai-incidents.html",
  "149": "pages/149-experiment-tracking-and-model-registry.html",
  "150": "pages/150-feature-stores.html",
  "151": "pages/151-drift-and-retraining.html",
  "152": "pages/152-deploying-classic-models.html",
  "153": "pages/153-data-pipelines.html",
  "154": "pages/154-recommendation-systems.html",
  "155": "pages/155-from-a-vague-request-to-an-ai-feature.html",
  "156": "pages/156-design-docs-for-ai-systems.html",
  "157": "pages/157-planning-work-that-might-fail.html",
  "158": "pages/158-leading-ai-work.html",
  "159": "pages/159-customer-facing-work.html",
  "160": "pages/160-ai-system-design-interview.html",
  "161": "pages/161-trade-offs.html",
  "A1": "pages/a1-chatgpt-style-assistant.html",
  "A2": "pages/a2-enterprise-search-50m-private-pdfs.html",
  "A3": "pages/a3-customer-support-agent.html",
  "A4": "pages/a4-ai-search-engine-with-citations.html",
  "A5": "pages/a5-code-autocomplete.html",
  "A6": "pages/a6-autonomous-coding-agent.html",
  "A7": "pages/a7-real-time-voice-assistant.html",
  "A8": "pages/a8-insurance-claims-agent.html",
  "A9": "pages/a9-document-extraction-pipeline.html",
  "A10": "pages/a10-analytics-assistant.html",
  "A11": "pages/a11-deep-research-agent.html",
  "A12": "pages/a12-personal-assistant-with-memory.html",
  "A13": "pages/a13-meeting-notes-and-summaries.html",
  "A14": "pages/a14-content-moderation-with-llms.html",
  "A15": "pages/a15-multi-agent-collaboration-system.html",
  "A16": "pages/a16-text-to-image-service.html",
  "A17": "pages/a17-llm-inference-service.html",
  "A18": "pages/a18-company-wide-llm-gateway.html",
  "A19": "pages/a19-usage-metering-and-gpu-credits.html",
  "A20": "pages/a20-llm-playground.html",
  "A21": "pages/a21-eval-and-monitoring-platform.html",
  "A22": "pages/a22-agent-platform-for-many-customers.html",
  "A23": "pages/a23-guardrail-and-pii-proxy.html",
  "A24": "pages/a24-fine-tuning-service.html",
  "A25": "pages/a25-vector-database.html",
  "A26": "pages/a26-llm-training-cluster.html",
  "A27": "pages/a27-video-recommendations.html",
  "A28": "pages/a28-real-time-fraud-detection.html",
  "A29": "pages/a29-ad-click-prediction.html",
  "A30": "pages/a30-e-commerce-search-ranking.html",
  "A31": "pages/a31-visual-search.html",
  "A32": "pages/a32-self-driving-data-pipeline.html",
  "A33": "pages/a33-finale-live-threat-detection.html",
  "B1": "pages/b1-autograd-engine.html",
  "B2": "pages/b2-classic-ml-in-numpy.html",
  "B3": "pages/b3-bpe-tokenizer.html",
  "B4": "pages/b4-multi-head-attention.html",
  "B5": "pages/b5-gqa-with-a-kv-cache.html",
  "B6": "pages/b6-a-small-gpt-trained.html",
  "B7": "pages/b7-fix-a-broken-transformer.html",
  "B8": "pages/b8-sampling-and-beam-search.html",
  "B9": "pages/b9-lora-layer.html",
  "B10": "pages/b10-bm25-and-hybrid-search.html",
  "B11": "pages/b11-mini-vector-index.html",
  "B12": "pages/b12-rag-with-no-framework.html",
  "B13": "pages/b13-agent-loop-with-no-framework.html",
  "B14": "pages/b14-mcp-server-and-an-agent-skill.html",
  "B15": "pages/b15-async-llm-client.html",
  "B16": "pages/b16-dynamic-batching-server.html",
  "B17": "pages/b17-eval-harness-with-an-llm-judge.html",
  "B18": "pages/b18-classic-ml-project-end-to-end.html",
  "B19": "pages/b19-serve-and-load-test-an-open-model.html",
  "B20": "pages/b20-mini-llm-gateway.html",
  "B21": "pages/b21-trace-and-monitor-an-llm-app.html",
  "B22": "pages/b22-attack-and-defend-your-own-agent.html",
  "B23": "pages/b23-deploy-an-llm-app-to-the-cloud.html",
  "B24": "pages/b24-voice-or-document-vision-mini-app.html",
  "B25": "pages/b25-train-on-more-than-one-gpu.html",
  "B26": "pages/b26-practical-coding-rounds.html",
  "B27": "pages/b27-sql-and-data-cleaning-round.html",
  "B28": "pages/b28-data-structures-and-algorithms-patterns.html",
  "B29": "pages/b29-async-python-for-ai.html",
  "B30": "pages/b30-typed-tested-ai-code.html",
  "B31": "pages/b31-typescript-for-ai-features.html",
  "B32": "pages/b32-working-well-with-ai-coding-tools.html",
  "B33": "pages/b33-project-1-production-rag.html",
  "B34": "pages/b34-project-2-agent-with-guardrails.html",
  "B35": "pages/b35-project-3-fine-tune-and-serve-a-model.html",
  "B36": "pages/b36-project-4-an-open-source-contribution.html",
  "B37": "pages/b37-the-interview-rounds.html",
  "B38": "pages/b38-concept-drills.html",
  "B39": "pages/b39-project-deep-dive.html",
  "B40": "pages/b40-take-home-and-live-builds.html",
  "B41": "pages/b41-behavioural-stories.html",
  "B42": "pages/b42-full-mock-interviews.html"
 }
};
