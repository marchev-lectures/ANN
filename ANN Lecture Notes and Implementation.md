# **Advanced Architectures in Neural Computing: From Perceptrons to Kolmogorov-Arnold Networks**

## **1\. Introduction to Neural Architecture Evolution**

The trajectory of Artificial Neural Networks (ANNs) represents one of the most significant intellectual developments in modern computer science. From the early, rigid logic of the perceptron to the fluid, self-organizing dynamics of Kolmogorov-Arnold Networks, the field has evolved not merely by adding layers, but by fundamentally rethinking how mathematical functions can be approximated, optimized, and generalized.

This report serves as a comprehensive set of advanced lecture notes designed for graduate-level study. It explores a curated spectrum of fourteen neural architectures, ordered not just by chronological appearance but by structural and conceptual complexity. We begin with the foundational **Feedforward Networks**, which established the paradigm of error-based learning. We move through the probabilistic landscapes of **Boltzmann Machines** and the topological mappings of **Self-Organizing Maps**, architectures that draw heavily from statistical physics and biology.

We then traverse the era of inductive bias, where architectures like **CNNs** and **RNNs** were engineered to exploit the spatial and temporal structures of data. The narrative continues into the modern era of **Transformers** and **Generative Adversarial Networks (GANs)**, which have redefined scalability and creativity in AI. Finally, we arrive at the frontier: **Spiking Neural Networks (SNNs)** that attempt to mimic the energy efficiency of the brain, **Graph Neural Networks (GNNs)** that process non-Euclidean relationships, and the newly proposed **Kolmogorov-Arnold Networks (KANs)**, which challenge the very assumption that activation functions must reside on neurons.

Throughout this analysis, we will rigorously examine the theoretical underpinnings of each model, including their mathematical derivations and energy landscapes. We will dissect tuning mechanisms, distinguishing between heuristics and theoretically grounded hyperparameters. Crucially, we provide practical implementation strategies across the three dominant frameworks—**TensorFlow/Keras**, **PyTorch**, and **Scikit-learn**—ensuring that theoretical knowledge can be translated into production-grade systems.

### **1.1 The Taxonomy of Neural Computation**

To navigate this "zoo" of architectures, it is helpful to categorize them based on their computational graphs and learning paradigms:

1. **Static Feedforward:** (MLP, RBF, GMDH, KAN) Information flows unidirectionally; the graph is acyclic.  
2. **Dynamic/Recurrent:** (RNN, SNN, Boltzmann) The graph contains cycles, implying a temporal dimension or an iterative settling process toward an energy minimum.  
3. **Topological/Structured:** (CNN, GNN, SOM) The architecture imposes strict constraints on connectivity to reflect the geometry of the input data (grids, graphs, or manifolds).  
4. **Hybrid/Logic-Based:** (Neuro-Fuzzy) Systems that attempt to merge symbolic reasoning with sub-symbolic distributed representations.

## ---

**2\. Feedforward Neural Networks (Multilayer Perceptrons)**

### **2.1 Theoretical Foundations: The Universal Approximator**

The Multilayer Perceptron (MLP) is the workhorse of deep learning. While often viewed simply as "stacked linear layers with non-linearities," its theoretical significance is grounded in the **Universal Approximation Theorem** (Cybenko, 1989; Hornik, 1991). The theorem posits that a feedforward network with a single hidden layer containing a finite number of neurons can approximate any continuous function $f: ^n \\to \\mathbb{R}^m$ to arbitrary precision, provided the activation function is non-constant, bounded, and continuous.

This theorem shifts the problem of engineering from "Is it possible to model this?" to "Is it learnable?" and "Is it efficient?"

Mathematically, a layer $l$ performs the affine transformation followed by a non-linear activation $\\sigma$:

$$a^{(l)} \= \\sigma(W^{(l)} a^{(l-1)} \+ b^{(l)})$$

Where $W^{(l)}$ is the weight matrix and $b^{(l)}$ is the bias vector. The non-linearity $\\sigma$ is crucial; without it, a stack of any depth collapses into a single linear transformation $W' \= W^{(L)} \\dots W^{(1)}$.

#### **2.1.1 The Loss Landscape and Optimization**

Training an MLP involves minimizing a non-convex loss function $L(\\theta)$. Early fears that gradient descent would get stuck in local minima have largely been assuaged by the understanding that in high-dimensional spaces, **saddle points** are far more common and problematic than local minima. Saddle points have zero gradients but are not optima, slowing down convergence.

### **2.2 Tuning Mechanisms and Hyperparameters**

The performance of an MLP is heavily dependent on hyperparameters that control the optimization dynamics.

* **Initialization (He vs. Xavier):**  
  * **Xavier (Glorot) Initialization** keeps the variance of activations constant across layers. It is ideal for Sigmoid/Tanh activations.  
  * **He Initialization** is tailored for ReLU variants. It accounts for the fact that ReLU zeroes out half the inputs, requiring weights to be initialized with higher variance ($\\text{Var}(W) \= 2/n\_{in}$) to prevent signal decay.2  
* **Batch Normalization:**  
  * This technique normalizes layer inputs to have zero mean and unit variance. It smooths the optimization landscape, allowing for higher learning rates and reducing sensitivity to initialization.  
* **Dropout:**  
  * During training, neurons are randomly "dropped" (set to zero) with probability $p$. This prevents co-adaptation of features, effectively training an ensemble of $2^N$ thinned networks, which acts as strong regularization against overfitting.

### **2.3 Architecture Diagram**

Code snippet

graph LR  
    subgraph Input  
    x1((x1))  
    x2((x2))  
    x3((x3))  
    end  
    subgraph Hidden\_Layer\_1  
    h11((h1))  
    h12((h2))  
    h13((h3))  
    h14((h4))  
    end  
    subgraph Hidden\_Layer\_2  
    h21((h1))  
    h22((h2))  
    end  
    subgraph Output  
    y1((y1))  
    end  
    x1 & x2 & x3 \--\> h11 & h12 & h13 & h14  
    h11 & h12 & h13 & h14 \--\> h21 & h22  
    h21 & h22 \--\> y1  
    style Input fill:\#e1f5fe  
    style Output fill:\#fff3e0

### **2.4 Uses**

* **General:** Regression on tabular data, classification of feature vectors.  
* **Specific:** High-frequency trading (HFT) where latency is critical (shallow MLPs are fast), credit scoring models, and as the "projection head" in self-supervised learning frameworks like SimCLR.

### **2.5 Implementation**

#### **Scikit-learn**

Scikit-learn is ideal for baseline models on CPU. It uses the MLPClassifier or MLPRegressor.

Python

from sklearn.neural\_network import MLPClassifier  
from sklearn.preprocessing import StandardScaler  
from sklearn.datasets import make\_classification  
from sklearn.model\_selection import train\_test\_split

\# Data preparation is critical for MLPs  
X, y \= make\_classification(n\_samples=1000, n\_features=20, random\_state=1)  
X\_train, X\_test, y\_train, y\_test \= train\_test\_split(X, y, stratify=y)  
scaler \= StandardScaler()  
X\_train\_scaled \= scaler.fit\_transform(X\_train)  
X\_test\_scaled \= scaler.transform(X\_test)

\# MLP implementation  
\# hidden\_layer\_sizes=(100, 50): Two layers with 100 and 50 neurons  
\# solver='adam': Stochastic gradient-based optimizer  
\# alpha=1e-5: L2 regularization term  
mlp \= MLPClassifier(hidden\_layer\_sizes=(100, 50), max\_iter=300,   
                    alpha=1e-5, solver='adam', verbose=10,   
                    random\_state=1, learning\_rate\_init=0.001)  
mlp.fit(X\_train\_scaled, y\_train)  
print(f"Test Accuracy: {mlp.score(X\_test\_scaled, y\_test)}")

#### **PyTorch**

PyTorch offers granular control over the computation graph.3

Python

import torch  
import torch.nn as nn  
import torch.optim as optim

class FeedForwardNN(nn.Module):  
    def \_\_init\_\_(self, input\_size, hidden\_size, num\_classes):  
        super(FeedForwardNN, self).\_\_init\_\_()  
        self.network \= nn.Sequential(  
            nn.Linear(input\_size, hidden\_size),  
            nn.BatchNorm1d(hidden\_size),  \# Stabilize training  
            nn.ReLU(),  
            nn.Dropout(0.5),              \# Regularization  
            nn.Linear(hidden\_size, hidden\_size // 2),  
            nn.ReLU(),  
            nn.Linear(hidden\_size // 2, num\_classes)  
        )  
          
    def forward(self, x):  
        return self.network(x)

\# Training setup  
model \= FeedForwardNN(input\_size=20, hidden\_size=100, num\_classes=2)  
criterion \= nn.CrossEntropyLoss()  
optimizer \= optim.Adam(model.parameters(), lr=0.001)

\# Dummy training loop  
data \= torch.randn(64, 20) \# Batch of 64  
target \= torch.randint(0, 2, (64,))  
optimizer.zero\_grad()  
output \= model(data)  
loss \= criterion(output, target)  
loss.backward()  
optimizer.step()

#### **TensorFlow/Keras**

Keras provides a high-level API for rapid prototyping.4

Python

import tensorflow as tf  
from tensorflow.keras import layers, models

model \= models.Sequential()

model.compile(optimizer='adam',  
              loss='sparse\_categorical\_crossentropy',  
              metrics=\['accuracy'\])

## ---

**3\. Radial Basis Function Networks (RBF)**

### **3.1 Theoretical Foundations: Local vs. Global**

While MLPs construct global approximations using hyperplanes (sigmoids/ReLUs) that stretch across the entire input space, Radial Basis Function (RBF) networks adopt a **local** approach. They resemble a "lookup table" where learning involves memorizing prototypes and interpolating between them.5

**Cover's Theorem** on the separability of patterns motivates RBFs. It states that a complex pattern-classification problem, cast in a high-dimensional space non-linearly, is more likely to be linearly separable than in a low-dimensional space. RBF networks project the input into a high-dimensional space defined by the distances to "center" vectors.

The activation of an RBF neuron is given by:

$$\\phi(x) \= \\exp\\left( \-\\frac{||x \- \\mu||^2}{2\\sigma^2} \\right)$$

Here, $\\mu$ is the center (prototype) and $\\sigma$ controls the width (receptive field). The output is a linear combination of these activations:

$$y \= \\sum\_{i=1}^N w\_i \\phi\_i(x)$$

### **3.2 Tuning Mechanisms**

The "Three-Phase" learning strategy is often employed, distinguishing RBFs from fully supervised MLPs:

1. **Centers ($\\mu$):** Typically determined via unsupervised clustering (e.g., **K-Means**).6 This ensures centers are placed where data density is highest.  
2. **Widths ($\\sigma$):** Can be set via heuristics (e.g., the average distance to the $k$ nearest neighbors). A small $\\sigma$ causes overfitting (memorization of single points), while a large $\\sigma$ causes underfitting (blurring of distinct classes).  
3. **Weights ($w$):** Solved via the pseudo-inverse (closed-form solution) or gradient descent (LMS algorithm).7

### **3.3 Architecture Diagram**

Code snippet

graph LR  
    I\[Input Vector x\] \--\> |Euclidean Dist| H1((RBF 1\<br\>Center μ1))  
    I \--\> |Euclidean Dist| H2((RBF 2\<br\>Center μ2))  
    I \--\> |Euclidean Dist| H3((RBF 3\<br\>Center μ3))  
    H1 \--\> |Weight w1| S  
    H2 \--\> |Weight w2| S  
    H3 \--\> |Weight w3| S  
    S \--\> O\[Output y\]  
    style H1 fill:\#ffe0b2  
    style H2 fill:\#ffe0b2  
    style H3 fill:\#ffe0b2

### **3.4 Uses**

* **General:** Interpolation of scattered data, function approximation.  
* **Specific:** Control systems (where local stability is required), predicting chaotic time series (Mackey-Glass equation), and solving classification problems with closed decision boundaries (e.g., a cluster of "Class A" surrounded entirely by "Class B").8

### **3.5 Implementation**

#### **PyTorch (Custom Layer)**

Since PyTorch lacks a native RBF layer, we implement a custom module. The RBFLayer computes the Gaussian kernel distance.5

Python

import torch  
import torch.nn as nn

class RBFLayer(nn.Module):  
    def \_\_init\_\_(self, in\_features, num\_centers, gamma=1.0):  
        super(RBFLayer, self).\_\_init\_\_()  
        self.in\_features \= in\_features  
        self.num\_centers \= num\_centers  
        self.gamma \= gamma  
          
        \# Centers are parameters that can be learned or initialized  
        self.centers \= nn.Parameter(torch.Tensor(num\_centers, in\_features))  
        nn.init.normal\_(self.centers, 0, 1) \# Initialize randomly

    def forward(self, x):  
        \# x shape: (batch\_size, in\_features)  
        \# centers shape: (num\_centers, in\_features)  
          
        \# Broadcasting to compute pairwise distance  
        \# Result shape: (batch\_size, num\_centers)  
        x\_expanded \= x.unsqueeze(1)   
        c\_expanded \= self.centers.unsqueeze(0)  
          
        \# Squared Euclidean distance  
        dist\_sq \= (x\_expanded \- c\_expanded).pow(2).sum(-1)  
          
        \# Gaussian activation  
        return torch.exp(-self.gamma \* dist\_sq)

class RBFNetwork(nn.Module):  
    def \_\_init\_\_(self, in\_dim, num\_centers, out\_dim):  
        super(RBFNetwork, self).\_\_init\_\_()  
        self.rbf \= RBFLayer(in\_dim, num\_centers)  
        self.linear \= nn.Linear(num\_centers, out\_dim)  
          
    def forward(self, x):  
        features \= self.rbf(x)  
        return self.linear(features)

#### **TensorFlow/Keras**

Similarly, in Keras, we subclass the Layer object.8

Python

import tensorflow as tf  
from tensorflow.keras.layers import Layer

class RBFLayer(Layer):  
    def \_\_init\_\_(self, units, gamma, \*\*kwargs):  
        super(RBFLayer, self).\_\_init\_\_(\*\*kwargs)  
        self.units \= units  
        self.gamma \= gamma

    def build(self, input\_shape):  
        self.centers \= self.add\_weight(name='centers',  
                                       shape=(self.units, input\_shape),  
                                       initializer='uniform',  
                                       trainable=True)  
        super(RBFLayer, self).build(input\_shape)

    def call(self, inputs):  
        \# inputs: (batch, features) \-\> (batch, 1, features)  
        \# centers: (units, features) \-\> (1, units, features)  
        diff \= tf.expand\_dims(inputs, 1) \- tf.expand\_dims(self.centers, 0)  
        l2 \= tf.reduce\_sum(tf.square(diff), axis=-1)  
        return tf.exp(-self.gamma \* l2)

#### **Scikit-learn**

Scikit-learn uses RBFSampler to approximate the feature map of an RBF kernel, allowing a linear classifier to act like an RBF network.5

Python

from sklearn.kernel\_approximation import RBFSampler  
from sklearn.linear\_model import SGDClassifier

\# Project data into higher dimensional space (Monte Carlo approximation)  
rbf\_feature \= RBFSampler(gamma=1, random\_state=1, n\_components=100)  
X\_features \= rbf\_feature.fit\_transform(X\_train)

\# Linearly separate in the new space  
clf \= SGDClassifier(max\_iter=100)  
clf.fit(X\_features, y\_train)

## ---

**4\. Self-Organizing Maps (SOM)**

### **4.1 Theoretical Foundations: Competitive Learning**

The Self-Organizing Map (SOM), or Kohonen Network, stands apart as an unsupervised learning algorithm that relies on **competitive learning** rather than error correction. Inspired by the topological arrangement of sensory cortices in the brain (e.g., the tonotopic map in the auditory cortex), SOMs project high-dimensional data onto a low-dimensional grid (usually 2D) while preserving topology.10

The core mechanism is the "Winner-Takes-All" principle. For every input vector $x$:

1. **Competition:** Every neuron $j$ in the grid computes its distance to $x$: $d\_j \= ||x \- w\_j||$.  
2. **Selection:** The neuron with the smallest distance is the **Best Matching Unit (BMU)**.  
3. **Cooperation:** The BMU and its neighbors in the grid are updated.  
4. Adaptation: Weights are pulled closer to $x$:

   $$w\_j(t+1) \= w\_j(t) \+ \\eta(t) h(j, BMU) (x \- w\_j(t))$$

   Here, $h(j, BMU)$ is a neighborhood function (like a Gaussian) that decays with the distance on the grid, not the distance in the input space.11

### **4.2 Tuning Mechanisms**

* **Grid Topology:** Rectangular or Hexagonal. Hexagonal provides more neighbors (6 vs 4\) and smoother maps.  
* **Learning Rate Decay ($\\eta(t)$):** Must decay over time. High initial rates allow global ordering (unfolding the map), while low final rates allow fine-tuning (minimizing quantization error).  
* **Neighborhood Radius ($\\sigma(t)$):** Must also decay. It starts large (covering half the map) to establish broad structures and shrinks to 1 (only the BMU updates) to refine local details.10

### **4.3 Uses**

* **General:** Dimensionality reduction (similar to PCA/t-SNE but creates a discrete map), data visualization, clustering.  
* **Specific:** Detecting regime shifts in financial data, color quantization, and anomaly detection (inputs with high quantization error are outliers).12

### **4.4 Implementation**

#### **Python (MiniSom)**

The minisom library is the standard Python implementation.10

Python

from minisom import MiniSom  
import numpy as np

\# Data: Random colors  
data \= np.random.rand(100, 3) 

\# Initialization: 6x6 grid, input dim 3  
\# sigma=0.5: spread of neighborhood  
\# learning\_rate=0.5: initial adaptation speed  
som \= MiniSom(6, 6, 3, sigma=0.5, learning\_rate=0.5)

\# Initialize weights to match principal components of data (speeds up convergence)  
som.pca\_weights\_init(data)

\# Train  
som.train(data, 1000) \# 1000 iterations

\# Visualization: Distance map (U-Matrix)  
\# Darker areas mean neurons are close (clusters), light areas mean boundaries  
import matplotlib.pyplot as plt  
plt.pcolor(som.distance\_map().T, cmap='bone\_r')   
plt.colorbar()  
plt.show()

#### **Scikit-learn Ecosystem**

Using sklearn-som wrapper.11

Python

from sklearn\_som.som import SOM  
from sklearn import datasets

iris \= datasets.load\_iris()  
iris\_data \= iris.data

\# m=3, n=1: A 1D line of 3 neurons (simple clustering)  
iris\_som \= SOM(m=3, n=1, dim=4)  
iris\_som.fit(iris\_data)  
predictions \= iris\_som.predict(iris\_data)

#### **PyTorch**

Implementing SOMs on GPU is beneficial for large datasets. This snippet calculates distances and updates weights using tensor operations.15

Python

import torch

class TorchSOM(torch.nn.Module):  
    def \_\_init\_\_(self, m, n, dim, n\_iter=100):  
        super().\_\_init\_\_()  
        self.m, self.n \= m, n  
        self.dim \= dim  
        self.weights \= torch.randn(m \* n, dim)  
        self.n\_iter \= n\_iter

    def forward(self, x):  
        \# Calculate pairwise distance between input x and all weights  
        \# x: (batch, dim), weights: (m\*n, dim)  
        dists \= torch.cdist(x, self.weights)  
          
        \# Find BMU indices (min distance)  
        bmu\_indices \= torch.argmin(dists, dim=1)  
        return bmu\_indices  
      
    \# Note: Full training logic with neighborhood decay requires  
    \# a custom training loop updating self.weights manually.

## ---

**5\. Boltzmann Machines**

### **5.1 Theoretical Foundations: Energy-Based Models**

Boltzmann Machines represent a shift from deterministic function approximation to stochastic generative modeling. Rooted in statistical mechanics, they define a probability distribution over the state of the system based on an **Energy Function** $E$.

For a configuration of visible units $v$ and hidden units $h$, the energy is:

$$E(v, h) \= \-v^T W h \- b^T v \- c^T h$$

The probability of this configuration is given by the Boltzmann distribution:

$$P(v, h) \= \\frac{e^{-E(v, h)}}{Z}$$

Where $Z$ (the partition function) is the sum of exponentials of energies of all possible configurations. Calculating $Z$ is computationally intractable ($2^{N}$ terms), which led to the invention of the Restricted Boltzmann Machine (RBM).  
In an RBM, connections exist only between visible and hidden layers (bipartite graph), not within layers. This conditional independence allows efficient sampling:

$$P(h\_j=1 | v) \= \\sigma(W\_{\\cdot j}^T v \+ c\_j)$$

$$P(v\_i=1 | h) \= \\sigma(W\_{i \\cdot} h \+ b\_i)$$

### **5.2 Tuning Mechanisms: Contrastive Divergence**

Since we cannot compute the true gradient of the log-likelihood (which requires $Z$), we use **Contrastive Divergence (CD-k)**.17 This approximates the gradient by running a Gibbs sampling chain for only $k$ steps (often $k=1$).

* **Positive Phase:** Clamp data vector $v$ on visible units, compute hidden probabilities, sample $h$. Calculate correlation $\\langle v\_i h\_j \\rangle\_{data}$.  
* **Negative Phase:** Reconstruct $v'$ from $h$, then resample $h'$. Calculate correlation $\\langle v'\_i h'\_j \\rangle\_{model}$.  
* **Weight Update:** $\\Delta W \= \\eta (\\langle v h \\rangle\_{data} \- \\langle v' h' \\rangle\_{model})$.  
* **Tuning:** The learning rate $\\eta$ must be small. Momentum is crucial. As training progresses, $k$ can be increased to improve the approximation of the model distribution.

### **5.3 Architecture Diagram**

Code snippet

graph TD  
    subgraph Hidden  
    H1((h1)) \--- H2((h2)) \--- H3((h3))  
    end  
    subgraph Visible  
    V1((v1)) \--- V2((v2)) \--- V3((v3)) \--- V4((v4))  
    end  
    H1 \--- V1 & V2 & V3 & V4  
    H2 \--- V1 & V2 & V3 & V4  
    H3 \--- V1 & V2 & V3 & V4  
    style Hidden fill:\#ef5350  
    style Visible fill:\#42a5f5

### **5.4 Uses**

* **General:** Unsupervised feature learning, dimensionality reduction, recommender systems (Collaborative Filtering).  
* **Specific:** Modeling binary data (e.g., Ising models in physics), initializing Deep Belief Networks.

### **5.5 Implementation (PyTorch)**

RBMs are rarely supported natively in modern libraries, requiring "from scratch" implementation.19

Python

import torch

class RBM(torch.nn.Module):  
    def \_\_init\_\_(self, n\_vis, n\_hid, k=1):  
        super(RBM, self).\_\_init\_\_()  
        self.W \= torch.randn(n\_hid, n\_vis) \* 0.01  
        self.v\_bias \= torch.zeros(n\_vis)  
        self.h\_bias \= torch.zeros(n\_hid)  
        self.k \= k \# CD-k steps  
      
    def sample\_h(self, v):  
        \# Propagate visible \-\> hidden  
        \# P(h=1|v) \= sigmoid(W\*v \+ c)  
        activation \= torch.matmul(v, self.W.t()) \+ self.h\_bias  
        prob \= torch.sigmoid(activation)  
        return prob, torch.bernoulli(prob)  
      
    def sample\_v(self, h):  
        \# Propagate hidden \-\> visible  
        \# P(v=1|h) \= sigmoid(W'\*h \+ b)  
        activation \= torch.matmul(h, self.W) \+ self.v\_bias  
        prob \= torch.sigmoid(activation)  
        return prob, torch.bernoulli(prob)  
          
    def contrastive\_divergence(self, v\_data):  
        \# Positive phase  
        p\_h0, h0 \= self.sample\_h(v\_data)  
          
        \# Negative phase (Gibbs Sampling)  
        hk \= h0  
        for \_ in range(self.k):  
            p\_vk, vk \= self.sample\_v(hk)  
            p\_hk, hk \= self.sample\_h(vk)  
              
        return v\_data, p\_h0, vk, p\_hk

    def train\_step(self, v\_data, lr=0.01):  
        v0, ph0, vk, phk \= self.contrastive\_divergence(v\_data)  
          
        \# Approximate gradients  
        \# \<vh\>\_data \- \<vh\>\_model  
        positive\_grad \= torch.matmul(ph0.t(), v0)  
        negative\_grad \= torch.matmul(phk.t(), vk)  
          
        self.W \+= lr \* (positive\_grad \- negative\_grad) / v\_data.size(0)  
        self.v\_bias \+= lr \* torch.mean(v0 \- vk, dim=0)  
        self.h\_bias \+= lr \* torch.mean(ph0 \- phk, dim=0)

## ---

**6\. Deep Belief Networks (DBN)**

### **6.1 Theoretical Foundations: Greedy Layer-Wise Learning**

Deep Belief Networks (DBNs) played a pivotal role in the "Deep Learning Revolution" of 2006 (Hinton et al.). Before DBNs, training deep networks from random initialization was difficult due to vanishing gradients.

A DBN is a stack of RBMs. The training process is **Greedy and Layer-Wise**:

1. Train the first RBM (Input $\\leftrightarrow$ Hidden 1\) to model the input distribution.  
2. Freeze the first RBM. Use its hidden activations $h\_1$ as the input data for the second RBM (Hidden 1 $\\leftrightarrow$ Hidden 2).  
3. Repeat until the top layer.  
4. **Fine-Tuning:** Unroll the stack into a standard feedforward encoder-decoder or classifier and refine weights using Backpropagation.1

This process effectively places the network weights in a "good basin of attraction" before supervised learning starts, solving the initialization problem.

### **6.2 Tuning Mechanisms**

* **Pre-training Epochs:** Each RBM layer must converge before moving to the next.  
* **Sparsity Target:** Adding a penalty to keep hidden unit activations close to 0 (sparse) forces the DBN to learn distinct, meaningful features rather than distributed noise.  
* **Input Standardization:** Real-valued inputs (Gaussian-Bernoulli RBMs) require careful scaling (zero mean, unit variance).19

### **6.3 Uses**

* **General:** Semi-supervised learning (utilizing large unlabeled datasets for pre-training), robust feature extraction.  
* **Specific:** Generating digits (MNIST), collaborative filtering, and handling missing data (by Gibbs sampling the missing values).

### **6.4 Implementation (PyTorch)**

We typically wrap the RBM class defined above into a DBN class.21

Python

class DBN(torch.nn.Module):  
    def \_\_init\_\_(self, layers\_sizes):  
        super(DBN, self).\_\_init\_\_()  
        self.rbms \=  
        for i in range(len(layers\_sizes) \- 1):  
            rbm \= RBM(layers\_sizes\[i\], layers\_sizes\[i+1\])  
            self.rbms.append(rbm)  
      
    def pretrain(self, input\_data, epochs, lr):  
        data \= input\_data  
        for i, rbm in enumerate(self.rbms):  
            print(f"Training Layer {i+1}")  
            for epoch in range(epochs):  
                rbm.train\_step(data, lr)  
            \# Transform data for next layer  
            \_, data \= rbm.sample\_h(data)  
              
    def forward(self, x):  
        \# Acts as a feedforward pass after training  
        for rbm in self.rbms:  
            probs, \_ \= rbm.sample\_h(x)  
            x \= probs  
        return x

## ---

**7\. Group Method of Data Handling (GMDH)**

### **7.1 Theoretical Foundations: Self-Organizing Polynomials**

Often called the "first deep learning algorithm" (Ivakhnenko, 1968), GMDH is a self-organizing inductive system. Unlike MLPs where the user specifies the architecture (layers, neurons) a priori, GMDH **evolves** the structure based on the data complexity.22

GMDH builds a network of polynomial neurons. Each neuron approximates the output using the Kolmogorov-Gabor polynomial of two inputs $x\_i, x\_j$:

$$y \= a \+ bx\_i \+ cx\_j \+ dx\_i^2 \+ ex\_j^2 \+ fx\_ix\_j$$

The Algorithm:

1. **Layer 1:** Take all pairs of input features. Train a quadratic polynomial for each pair to predict the target $y$.  
2. **Selection:** Evaluate all neurons on a validation set (external criterion). Keep only the best $N$ neurons.  
3. **Layer 2:** Use the outputs of the selected neurons as inputs for the next layer.  
4. **Stop:** When the validation error on the new layer is higher than the previous layer (overfitting begins).

### **7.2 Tuning Mechanisms**

* **External Criterion:** The metric used for selection (e.g., Regularity Criterion, Unbiasedness Criterion). This prevents overfitting by validating on unseen data at every layer.  
* **Admixed Features:** Allowing original inputs to "skip" layers and be reintroduced in deeper layers improves performance for complex dependencies.23

### **7.3 Uses**

* **General:** Time-series forecasting, data mining on small, noisy datasets (where MLPs overfit).  
* **Specific:** Recent works (2024-2025) apply GMDH to **Time Scale Control** (UTC forecasting) and **Model-Free Adaptive Control** for unknown nonlinear systems, citing its ability to eliminate distortions in quantized data.24

### **7.4 Implementation (GmdhPy)**

GmdhPy provides a Scikit-learn compatible interface.22

Python

\# pip install gmdhpy  
from gmdhpy.gmdh import Regressor

\# Initialize GMDH  
\# criterion\_type='validate': Uses a validation set to select neurons  
\# ref\_functions=('quadratic',): Uses quadratic polynomials  
model \= Regressor(ref\_functions=('quadratic',),  
                  criterion\_type='validate',  
                  feature\_names=\['x1', 'x2', 'x3'\],  
                  admix\_features=True, \# Allow skip connections  
                  n\_jobs=-1) \# Parallel processing

\# Fit model (Training and Validation split happens internally or explicitly)  
model.fit(X\_train, y\_train)

\# Predict  
predictions \= model.predict(X\_test)  
print(f"Selected Layers: {model.get\_best\_layer\_index()}")

## ---

**8\. Neuro-Fuzzy Systems (ANFIS)**

### **8.1 Theoretical Foundations: Interpretable AI**

Neuro-Fuzzy systems, specifically the **Adaptive Neuro-Fuzzy Inference System (ANFIS)**, merge the learning capability of neural networks with the interpretability of fuzzy logic.

ANFIS maps inputs to outputs using If-Then rules. For example:  
If Speed is High and Distance is Short, Then Brake is Hard.  
The architecture consists of 5 layers 27:

1. Fuzzification: Input variables are converted to membership values (0 to 1\) using functions like Gaussians.

   $$\\mu\_{A}(x) \= \\exp\\left(-\\frac{(x-c)^2}{2\\sigma^2}\\right)$$  
2. Product Layer: Computes the firing strength of rules (AND logic).

   $$w\_i \= \\mu\_{A}(x) \\times \\mu\_{B}(y)$$  
3. **Normalization:** Normalizes firing strengths ($w\_i / \\sum w$).  
4. **Defuzzification (Consequent):** Computes the output of each rule, typically a linear equation: $f\_i \= p\_i x \+ q\_i y \+ r\_i$.  
5. **Output:** Sums the weighted rule outputs.

### **8.2 Tuning Mechanisms**

* **Hybrid Learning:** ANFIS uses a two-pass learning cycle.  
  * **Forward Pass:** Fix membership parameters, optimize consequent parameters ($p, q, r$) using **Least Squares Estimation (LSE)**.  
  * **Backward Pass:** Fix consequent parameters, optimize membership parameters ($c, \\sigma$) using **Gradient Descent**.  
* **Grid Partitioning:** Standard ANFIS generates rules for all combinations of membership functions. For $M$ inputs with $P$ functions, this yields $P^M$ rules (Rule Explosion), limiting ANFIS to low-dimensional problems.

### **8.3 Uses**

* **General:** Control systems, decision support where "black box" models are unacceptable.  
* **Specific:** **Medical Diagnosis** (e.g., tumor segmentation, predicting hospital length of stay) is a major application field. Recent 2024 studies utilized ANFIS to predict hospital Length of Stay (LOS) by interpreting demographic and diagnostic data with high explainability.28

### **8.4 Implementation (PyTorch S-ANFIS)**

Using the sanfis library built on PyTorch.29

Python

\# pip install sanfis  
import torch  
from sanfis import SANFIS

\# Define Membership Functions  
\# 2 Gaussian functions for each of the 3 input variables  
membfuncs \= \[  
    {'function': 'gaussian', 'n\_memb': 2},  
    {'function': 'gaussian', 'n\_memb': 2},  
    {'function': 'gaussian', 'n\_memb': 2}  
\]

\# Initialize model  
\# n\_input=3, n\_output=1  
model \= SANFIS(membfuncs, n\_input=3, n\_output=1)

\# Optimization (using PyTorch standard tools)  
optimizer \= torch.optim.Adam(model.parameters(), lr=0.01)  
loss\_fn \= torch.nn.MSELoss()

\# Training Loop  
for epoch in range(100):  
    pred \= model(X\_train\_tensor)  
    loss \= loss\_fn(pred, y\_train\_tensor)  
    optimizer.zero\_grad()  
    loss.backward()  
    optimizer.step()

## ---

**9\. Convolutional Neural Networks (CNN)**

### **9.1 Theoretical Foundations: Inductive Bias**

CNNs are the gold standard for grid-structured data (images, spectrograms). They introduce a strong **inductive bias**:

1. **Locality:** Features in images are spatially local (edges, textures).  
2. **Translation Invariance:** A cat in the top-left corner is the same as a cat in the bottom-right.

These biases are enforced via Convolution. Instead of full matrix multiplication, a small kernel $K$ slides over the input $I$:

$$(I \* K)(i, j) \= \\sum\_m \\sum\_n I(i+m, j+n) K(m, n)$$

This operation drastically reduces parameters compared to MLPs.

### **9.2 Tuning Mechanisms**

* **Receptive Field:** The region of the input that a neuron "sees". Deep stacks of small kernels (3x3) are preferred over single large kernels because they increase non-linearity and reduce parameters while maintaining the same receptive field.30  
* **Pooling (Max/Avg):** Reduces spatial dimensions, providing invariance to small shifts.  
* **Stride:** Controls the downsampling factor directly in the convolution layer.

### **9.3 Uses**

* **General:** Computer Vision (Classification, Object Detection, Segmentation).  
* **Specific:** Medical Imaging (detecting tumors in MRI), 1D-CNNs for time-series anomaly detection, and audio processing.

### **9.4 Implementation (TensorFlow/Keras)**

Python

import tensorflow as tf  
from tensorflow.keras import layers, models

def create\_cnn():  
    model \= models.Sequential()  
    \# Feature Extraction  
    model.add(layers.Conv2D(32, (3, 3), activation='relu', input\_shape=(32, 32, 3)))  
    model.add(layers.MaxPooling2D((2, 2)))  
    model.add(layers.Conv2D(64, (3, 3), activation='relu'))  
    model.add(layers.MaxPooling2D((2, 2)))  
    model.add(layers.Conv2D(64, (3, 3), activation='relu'))  
      
    \# Classification Head  
    model.add(layers.Flatten())  
    model.add(layers.Dense(64, activation='relu'))  
    model.add(layers.Dense(10)) \# 10 classes  
    return model

cnn \= create\_cnn()  
cnn.compile(optimizer='adam',   
            loss=tf.keras.losses.SparseCategoricalCrossentropy(from\_logits=True),  
            metrics=\['accuracy'\])

## ---

**10\. Recurrent Neural Networks (RNN)**

### **10.1 Theoretical Foundations: Dynamical Systems**

RNNs process sequences $x\_1, x\_2, \\dots, x\_T$ by maintaining a hidden state $h\_t$ that acts as a memory of the past.

$$h\_t \= \\tanh(W\_h h\_{t-1} \+ W\_x x\_t \+ b)$$

$$y\_t \= W\_y h\_t$$  
Standard RNNs suffer from the **Vanishing Gradient Problem** during Backpropagation Through Time (BPTT). Gradients involve repeated multiplication of the weight matrix $W\_h$. If the spectral radius of $W\_h$ is $\<1$, gradients vanish exponentially; if $\>1$, they explode.

This led to the **Long Short-Term Memory (LSTM)** unit. LSTMs introduce a **Cell State** $C\_t$ (long-term memory) regulated by gates:

* **Forget Gate:** What to discard from memory?  
* **Input Gate:** What to add to memory?  
* **Output Gate:** What to reveal as the hidden state?

### **10.2 Tuning Mechanisms**

* **Gradient Clipping:** Limits the norm of the gradient to prevent explosions.  
* **Teacher Forcing:** During training, feed the ground truth token $y\_{t-1}$ as input for step $t$ instead of the model's own prediction. This stabilizes training but can lead to exposure bias.  
* **Bidirectionality:** Processing sequence forwards and backwards simultaneously (BiLSTM) captures context from the future.

### **10.3 Uses**

* **General:** Natural Language Processing (NLP), Speech Recognition, Time Series Forecasting.  
* **Specific:** DNA sequence analysis, handwriting recognition.

### **10.4 Implementation (PyTorch LSTM)**

Python

import torch  
import torch.nn as nn

class RNNClassifier(nn.Module):  
    def \_\_init\_\_(self, input\_size, hidden\_size, num\_layers, num\_classes):  
        super(RNNClassifier, self).\_\_init\_\_()  
        self.hidden\_size \= hidden\_size  
        self.num\_layers \= num\_layers  
          
        \# LSTM Layer  
        \# batch\_first=True: Input shape is (batch, seq, feature)  
        self.lstm \= nn.LSTM(input\_size, hidden\_size, num\_layers, batch\_first=True)  
          
        \# Fully connected output  
        self.fc \= nn.Linear(hidden\_size, num\_classes)  
          
    def forward(self, x):  
        \# Initialize hidden and cell states  
        h0 \= torch.zeros(self.num\_layers, x.size(0), self.hidden\_size).to(x.device)  
        c0 \= torch.zeros(self.num\_layers, x.size(0), self.hidden\_size).to(x.device)  
          
        \# Forward propagate LSTM  
        out, \_ \= self.lstm(x, (h0, c0))  
          
        \# Decode the hidden state of the last time step  
        out \= self.fc(out\[:, \-1, :\])  
        return out

## ---

**11\. Generative Adversarial Networks (GANs)**

### **11.1 Theoretical Foundations: Game Theory**

GANs frame learning as a minimax zero-sum game between two networks:

1. **Generator (G):** Maps noise $z \\sim \\mathcal{N}(0, 1)$ to data space $x\_{fake} \= G(z)$.  
2. **Discriminator (D):** Distinguishes real data $x$ from fake data $G(z)$.

The objective function is:

$$\\min\_G \\max\_D V(D, G) \= \\mathbb{E}\_{x \\sim p\_{data}} \+ \\mathbb{E}\_{z \\sim p\_z}$$  
Ideally, this converges to a **Nash Equilibrium** where $p\_{model} \= p\_{data}$ and $D(x) \= 0.5$. In practice, training is unstable due to **Mode Collapse** (G produces only one image) and **Vanishing Gradients** (if D is too perfect, G gets no signal).

### **11.2 Tuning Mechanisms**

* **Label Smoothing:** Replace the target label $1.0$ (Real) with $0.9$ for the discriminator. This prevents D from becoming overconfident and providing useless gradients.  
* **Leaky ReLU:** Essential in the Discriminator to allow gradients to flow even when units are inactive.  
* **Different Learning Rates:** Often D requires a lower learning rate or more update steps ($k$ steps of D for 1 step of G).

### **11.3 Uses**

* **General:** Image synthesis, data augmentation.  
* **Specific:** Super-resolution, style transfer, drug discovery (generating molecular structures).

### **11.4 Implementation (PyTorch Loop)**

Python

\# Simplified Training Loop  
criterion \= nn.BCELoss()  
\# Optimizers  
opt\_d \= optim.Adam(D.parameters(), lr=0.0002, betas=(0.5, 0.999))  
opt\_g \= optim.Adam(G.parameters(), lr=0.0002, betas=(0.5, 0.999))

for epoch in range(epochs):  
    for real\_imgs, \_ in dataloader:  
          
        \# \--- Train Discriminator \---  
        opt\_d.zero\_grad()  
          
        \# Real Data  
        label\_real \= torch.ones(batch\_size, 1) \* 0.9 \# Label smoothing  
        output \= D(real\_imgs)  
        loss\_d\_real \= criterion(output, label\_real)  
          
        \# Fake Data  
        z \= torch.randn(batch\_size, latent\_dim)  
        fake\_imgs \= G(z)  
        label\_fake \= torch.zeros(batch\_size, 1)  
        output \= D(fake\_imgs.detach()) \# Detach to stop gradient to G  
        loss\_d\_fake \= criterion(output, label\_fake)  
          
        loss\_d \= loss\_d\_real \+ loss\_d\_fake  
        loss\_d.backward()  
        opt\_d.step()

        \# \--- Train Generator \---  
        opt\_g.zero\_grad()  
        label\_gen \= torch.ones(batch\_size, 1) \# Trick D to think these are real  
        output \= D(fake\_imgs)  
        loss\_g \= criterion(output, label\_gen)  
          
        loss\_g.backward()  
        opt\_g.step()

## ---

**12\. Transformers**

### **12.1 Theoretical Foundations: Attention is All You Need**

Transformers discarded recurrence entirely in favor of Self-Attention.  
The attention mechanism computes a weighted sum of values ($V$) based on the compatibility of queries ($Q$) and keys ($K$):

$$\\text{Attention}(Q, K, V) \= \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d\_k}}\\right)V$$

The factor $\\sqrt{d\_k}$ scales the dot products to prevent the softmax from entering regions with extremely small gradients.  
**Positional Encodings** (sine/cosine functions) are added to the input embeddings to inject information about the relative order of tokens, which attention sets would otherwise ignore.

### **12.2 Tuning Mechanisms: Warmup Steps**

Transformers are notoriously unstable at the start of training because the attention distribution is initially uniform (high entropy), leading to noisy gradients.  
Learning Rate Warmup:

1. Linearly increase LR from 0 to max\_lr over the first few thousand steps (e.g., 5-10% of total steps).31  
2. Decay LR (Cosine or Linear) for the remainder.  
   This "warmup" allows the model to settle into a stable area of the loss landscape before taking large steps.32

### **12.3 Uses**

* **General:** NLP (BERT, GPT), Machine Translation.  
* **Specific:** Vision Transformers (ViT) divide images into patches; AlphaFold uses transformers for protein structure prediction.

### **12.4 Implementation (Hugging Face / PyTorch)**

Python

from transformers import BertConfig, BertModel  
import torch

\# Configuration  
config \= BertConfig(  
    vocab\_size=30522,  
    hidden\_size=768,  
    num\_hidden\_layers=12,  
    num\_attention\_heads=12,  
    intermediate\_size=3072  
)

\# Initialize model from scratch  
model \= BertModel(config)

\# Dummy Input (Batch size 1, Sequence Length 10\)  
inputs \= torch.randint(0, 30522, (1, 10))  
outputs \= model(inputs)

\# outputs.last\_hidden\_state shape: (1, 10, 768\)

## ---

**13\. Spiking Neural Networks (SNN)**

### **13.1 Theoretical Foundations: Neuromorphic Computing**

SNNs represent the third generation of neural networks, bridging the gap between AI and biology. Unlike ANNs which communicate continuous values (rates), SNNs communicate via discrete binary spikes.

Leaky Integrate-and-Fire (LIF) Neuron:  
The membrane potential $U(t)$ evolves as:

$$\\tau \\frac{dU}{dt} \= \-(U \- U\_{rest}) \+ RI(t)$$

When $U(t) \\ge U\_{th}$, the neuron fires a spike $S(t)=1$ and resets $U(t) \\leftarrow U\_{rest}$.  
Surrogate Gradient:  
The spike function is a Heaviside step function, which is non-differentiable (derivative is 0 everywhere, infinite at threshold). To train SNNs with Backpropagation, we use a surrogate gradient in the backward pass (e.g., a sigmoid or arctan derivative) to approximate the spike derivative.33

### **13.2 Tuning Mechanisms**

* **Beta ($\\beta$):** The decay factor of the membrane potential per time step: $U\[t+1\] \= \\beta U\[t\] \+ (1-\\beta)I\[t\]$. Tuning $\\beta$ (typically 0.5-0.9) balances the neuron's "short-term memory." Lower $\\beta$ means faster forgetting.34  
* **Time Steps:** Training requires unrolling the network over $T$ time steps (e.g., 25-100).

### **13.3 Uses**

* **General:** Ultra-low power edge computing (neuromorphic hardware like Loihi).  
* **Specific:** Event-based vision (processing camera data that records changes, not frames).

### **13.4 Implementation (snnTorch)**

snnTorch integrates SNN dynamics into PyTorch.35

Python

\# pip install snntorch  
import snntorch as snn  
from snntorch import surrogate  
import torch.nn as nn

class SpikingNet(nn.Module):  
    def \_\_init\_\_(self):  
        super().\_\_init\_\_()  
        \# Surge gradient: Fast Sigmoid  
        spike\_grad \= surrogate.fast\_sigmoid(slope=25)  
          
        self.fc1 \= nn.Linear(784, 128)  
        \# LIF Neuron Layer 1  
        self.lif1 \= snn.Leaky(beta=0.5, spike\_grad=spike\_grad, init\_hidden=True)  
          
        self.fc2 \= nn.Linear(128, 10)  
        \# LIF Neuron Layer 2 (Output)  
        self.lif2 \= snn.Leaky(beta=0.5, spike\_grad=spike\_grad, output=True, init\_hidden=True)

    def forward(self, x):  
        \# x shape: (time\_steps, batch, features)  
        mem1 \= self.lif1.init\_leaky()  
        mem2 \= self.lif2.init\_leaky()  
          
        spk2\_rec \= \# Record output spikes  
          
        for step in range(x.size(0)):  
            cur1 \= self.fc1(x\[step\])  
            spk1, mem1 \= self.lif1(cur1, mem1)  
              
            cur2 \= self.fc2(spk1)  
            spk2, mem2 \= self.lif2(cur2, mem2)  
              
            spk2\_rec.append(spk2)  
              
        return torch.stack(spk2\_rec)

## ---

**14\. Graph Neural Networks (GNN)**

### **14.1 Theoretical Foundations: Non-Euclidean Deep Learning**

GNNs operate on data described by a graph $G=(V, E)$. The core operation is Neural Message Passing.  
For a node $v$, the representation $h\_v$ is updated by aggregating messages from neighbors $\\mathcal{N}(v)$:  
$$ h\_v^{(k)} \= \\sigma \\left( W^{(k)} \\cdot \\text{AGG} \\left( { h\_u^{(k-1)} : u \\in \\mathcal{N}(v) \\cup {v} } \\right) \\right) $$  
Common aggregators include Sum, Mean, or Max.  
**Graph Convolutional Network (GCN):** Uses a specific aggregation based on the normalized Laplacian matrix to perform a first-order approximation of spectral graph convolution.

### **14.2 Tuning Mechanisms: Oversmoothing**

A unique challenge in GNNs is **Oversmoothing**. As the number of layers increases, the repeated aggregation causes node representations to converge to the same value, making nodes indistinguishable.36

* **Solution:** Most GNNs are shallow (2-4 layers). For deeper networks, techniques like **DeepGAT** or residual connections are required to preserve node identity.38

### **14.3 Uses**

* **General:** Node classification, Link prediction.  
* **Specific:** Drug discovery (predicting molecular properties), Social network analysis, Recommendation systems (Pinterest GraphSage).

### **14.4 Implementation (PyTorch Geometric)**

PyG is the standard library for GNNs.39

Python

\# pip install torch-geometric  
import torch  
from torch\_geometric.nn import GCNConv  
import torch.nn.functional as F

class GCN(torch.nn.Module):  
    def \_\_init\_\_(self, num\_features, num\_classes):  
        super().\_\_init\_\_()  
        \# Two-layer GCN  
        self.conv1 \= GCNConv(num\_features, 16)  
        self.conv2 \= GCNConv(16, num\_classes)

    def forward(self, data):  
        x, edge\_index \= data.x, data.edge\_index  
          
        \# Layer 1  
        x \= self.conv1(x, edge\_index)  
        x \= F.relu(x)  
        x \= F.dropout(x, training=self.training)  
          
        \# Layer 2  
        x \= self.conv2(x, edge\_index)  
          
        return F.log\_softmax(x, dim=1)

## ---

**15\. Kolmogorov-Arnold Networks (KAN)**

### **15.1 Theoretical Foundations: Learnable Activations**

Kolmogorov-Arnold Networks (KANs), proposed in 2024, offer a fundamental rethinking of the MLP. While MLPs place learnable weights on edges and fixed activation functions on nodes, **KANs place learnable activation functions on edges** and simple summation on nodes.40

This is based on the Kolmogorov-Arnold Representation Theorem, which states that any multivariate continuous function can be represented as a finite composition of univariate functions and additions.

$$f(x) \= \\sum\_{q=1}^{2n+1} \\Phi\_q \\left( \\sum\_{p=1}^n \\phi\_{q,p}(x\_p) \\right)$$

In KANs, the univariate functions $\\phi$ are parameterized as B-Splines. This allows the network to "discover" the activation shape (e.g., sine, exp, or custom) required for the task.

### **15.2 Tuning Mechanisms: Grid Extension**

KANs introduce unique hyperparameters:

* **Grid Size ($G$):** The resolution of the B-spline. A coarser grid (low $G$) fits low-frequency components; a fine grid (high $G$) fits details.  
* **Grid Extension Strategy:** A powerful tuning method is to train with a coarse grid first, then extend to a finer grid (initializing new knots to match the coarse spline). This acts as a curriculum learning strategy, speeding up convergence.30  
* **Spline Order ($k$):** Typically 3 (cubic splines).

### **15.3 Architecture Diagram**

Code snippet

graph LR  
    subgraph Input  
    x1  
    x2  
    end  
    subgraph Learnable\_Edges  
    x1 \-- "Spline φ1(x)" \--\> S1  
    x2 \-- "Spline φ2(x)" \--\> S1  
    x1 \-- "Spline φ3(x)" \--\> S2  
    x2 \-- "Spline φ4(x)" \--\> S2  
    end  
    S1 \--\> Out  
    S2 \--\> Out

### **15.4 Uses**

* **General:** Function approximation with high accuracy and interpretability.  
* **Specific:** **Scientific Discovery** (Physics-Informed ML). KANs can reveal the underlying mathematical formula of the data (e.g., recovering $\\sin(x^2 \+ y)$) more readily than MLPs.42

### **15.5 Implementation (PyKAN)**

The pykan library is the reference implementation.40

Python

\# pip install pykan  
from kan import KAN  
import torch

\# Define KAN  
\# width=: 2 inputs, 5 hidden neurons, 1 output  
\# grid=5: Initial grid size  
\# k=3: Cubic B-splines  
model \= KAN(width=, grid=5, k=3, seed=42)

\# Create synthetic dataset: y \= exp(sin(pi\*x1) \+ x2^2)  
f \= lambda x: torch.exp(torch.sin(torch.pi\*x\[:,\]) \+ x\[:,\]\*\*2)  
dataset \= create\_dataset(f, n\_var=2)

\# Train using LBFGS (Second-order optimizer preferred for splines)  
model.train(dataset, opt="LBFGS", steps=20, lamb=0.01)

\# Plot the learned activation functions  
model.plot()

## ---

**16\. Final Comparison Table**

| Architecture | Primary Computation | Activation Location | Training Method | Best Use Case | Key Limitation |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **MLP** | Matrix Mult. | Node (Fixed) | Backprop | Tabular Data | Dense parameters, black box |
| **RBF** | Euclidean Dist. | Node (Local) | Hybrid (K-Means+LS) | Interpolation, Control | Curse of dimensionality |
| **SOM** | Distance (Comp.) | Node (Neighborhood) | Competitive | Clustering, Viz | No supervised target, edge effects |
| **Boltzmann** | Energy State | Stochastic | CD-k (Hebbian) | Generative features | Intractable partition function |
| **DBN** | Stacked RBM | Stochastic | Greedy Pre-train | Unsupervised Features | Superseded by modern archs |
| **GMDH** | Polynomial | Node (Evolves) | Inductive Selection | Forecasting (Small Data) | Heuristic structure selection |
| **Neuro-Fuzzy** | Logic Rules | MFs \+ Rules | Hybrid (LS+BP) | Explainable Control | Rule explosion in high dims |
| **CNN** | Convolution | Node | Backprop | Images, Grid Data | Fixed grid requirement |
| **RNN** | Recurrence | Node | BPTT | Sequences | Vanishing gradient, sequential |
| **GAN** | Minimax Game | Node | Adversarial | Image Generation | Mode collapse, unstable |
| **Transformer** | Self-Attention | Node | Backprop (Warmup) | NLP, Large Scale | Quadratic memory (standard) |
| **SNN** | Spikes (Time) | Node (LIF) | Surrogate Gradient | Low Power/Neuromorphic | Non-differentiable, latency |
| **GNN** | Message Passing | Node | Backprop | Social Nets, Molecules | Oversmoothing in deep layers |
| **KAN** | B-Splines | **Edge (Learnable)** | LBFGS/Backprop | Scientific Discovery | Slow training (Splines) |

#### **Works cited**

1. Learning PyTorch with Examples — PyTorch Tutorials 2.9.0+cu128 documentation, accessed December 7, 2025, [https://docs.pytorch.org/tutorials/beginner/pytorch\_with\_examples.html](https://docs.pytorch.org/tutorials/beginner/pytorch_with_examples.html)  
2. Create Custom Neural Network in PyTorch \- GeeksforGeeks, accessed December 7, 2025, [https://www.geeksforgeeks.org/deep-learning/create-custom-neural-network-in-pytorch/](https://www.geeksforgeeks.org/deep-learning/create-custom-neural-network-in-pytorch/)  
3. Build the Neural Network — PyTorch Tutorials 2.9.0+cu128 documentation, accessed December 7, 2025, [https://docs.pytorch.org/tutorials/beginner/basics/buildmodel\_tutorial.html](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html)  
4. Your First Deep Learning Project in Python with Keras Step-by-Step \- MachineLearningMastery.com, accessed December 7, 2025, [https://machinelearningmastery.com/tutorial-first-neural-network-python-keras/](https://machinelearningmastery.com/tutorial-first-neural-network-python-keras/)  
5. rssalessio/PytorchRBFLayer: Pytorch RBF Layer implements a radial basis function layer in Pytorch. Radial Basis networks can be used to approximate functions. \- GitHub, accessed December 7, 2025, [https://github.com/rssalessio/PytorchRBFLayer](https://github.com/rssalessio/PytorchRBFLayer)  
6. PetraVidnerova/rbf\_keras: RBF layer for Keras \- GitHub, accessed December 7, 2025, [https://github.com/PetraVidnerova/rbf\_keras](https://github.com/PetraVidnerova/rbf_keras)  
7. Is it possible to build a Radial Function Network (RBF) using Torch? \- Quora, accessed December 7, 2025, [https://www.quora.com/Is-it-possible-to-build-a-Radial-Function-Network-RBF-using-Torch](https://www.quora.com/Is-it-possible-to-build-a-Radial-Function-Network-RBF-using-Torch)  
8. Radial Basis Networks and Custom Keras Layers \- Kaggle, accessed December 7, 2025, [https://www.kaggle.com/code/residentmario/radial-basis-networks-and-custom-keras-layers](https://www.kaggle.com/code/residentmario/radial-basis-networks-and-custom-keras-layers)  
9. Keras RBF Layer (GaussianKernel) Quick Start \- Kaggle, accessed December 7, 2025, [https://www.kaggle.com/code/wordroid/keras-rbf-layer-gaussiankernel-quick-start](https://www.kaggle.com/code/wordroid/keras-rbf-layer-gaussiankernel-quick-start)  
10. Self-Organizing Maps: An Intuitive Guide with Python Examples \- DataCamp, accessed December 7, 2025, [https://www.datacamp.com/tutorial/self-organizing-maps](https://www.datacamp.com/tutorial/self-organizing-maps)  
11. rileypsmith/sklearn-som: A simple, rectangular self-organizing map with methods similar to clustering methods in Scikit Learn. \- GitHub, accessed December 7, 2025, [https://github.com/rileypsmith/sklearn-som](https://github.com/rileypsmith/sklearn-som)  
12. A Beginner's Guide to Self Organizing Map (SOM) — Deep Learning \- Medium, accessed December 7, 2025, [https://medium.com/@soumallya160/a-beginners-guide-to-self-organizing-map-som-deep-learning-e0e30a7534e3](https://medium.com/@soumallya160/a-beginners-guide-to-self-organizing-map-som-deep-learning-e0e30a7534e3)  
13. red\_circle: MiniSom is a minimalistic implementation of the Self Organizing Maps \- GitHub, accessed December 7, 2025, [https://github.com/JustGlowing/minisom](https://github.com/JustGlowing/minisom)  
14. sklearn-som \- PyPI, accessed December 7, 2025, [https://pypi.org/project/sklearn-som/](https://pypi.org/project/sklearn-som/)  
15. \[2510.11147\] torchsom: The Reference PyTorch Library for Self-Organizing Maps \- arXiv, accessed December 7, 2025, [https://arxiv.org/abs/2510.11147](https://arxiv.org/abs/2510.11147)  
16. Efficient Large Dimensional Self-Organising Maps with PyTorch | Towards Data Science, accessed December 7, 2025, [https://towardsdatascience.com/efficient-large-dimensional-self-organising-maps-with-pytorch-8f5c2b4c66e2/](https://towardsdatascience.com/efficient-large-dimensional-self-organising-maps-with-pytorch-8f5c2b4c66e2/)  
17. Contrastive Divergence in Restricted Boltzmann Machines \- GeeksforGeeks, accessed December 7, 2025, [https://www.geeksforgeeks.org/deep-learning/contrastive-divergence-in-restricted-boltzmann-machines/](https://www.geeksforgeeks.org/deep-learning/contrastive-divergence-in-restricted-boltzmann-machines/)  
18. Mastering Contrastive Divergence for Restricted Boltzmann Machines \- YouTube, accessed December 7, 2025, [https://www.youtube.com/watch?v=uQyVhtxQvEc](https://www.youtube.com/watch?v=uQyVhtxQvEc)  
19. mehulrastogi/Deep-Belief-Network-pytorch \- GitHub, accessed December 7, 2025, [https://github.com/mehulrastogi/Deep-Belief-Network-pytorch](https://github.com/mehulrastogi/Deep-Belief-Network-pytorch)  
20. Deep Belief Network (DBN) in Deep Learning \- GeeksforGeeks, accessed December 7, 2025, [https://www.geeksforgeeks.org/deep-learning/deep-belief-network-dbn-in-deep-learning/](https://www.geeksforgeeks.org/deep-learning/deep-belief-network-dbn-in-deep-learning/)  
21. AmanPriyanshu/Deep-Belief-Networks-in-PyTorch: The aim of this repository is to create RBMs, EBMs and DBNs in generalized manner, so as to allow modification and variation in model types. \- GitHub, accessed December 7, 2025, [https://github.com/AmanPriyanshu/Deep-Belief-Networks-in-PyTorch](https://github.com/AmanPriyanshu/Deep-Belief-Networks-in-PyTorch)  
22. kvoyager/GmdhPy: Multilayered iterational algorithm of the Group Method of Data Handling \- GitHub, accessed December 7, 2025, [https://github.com/kvoyager/GmdhPy](https://github.com/kvoyager/GmdhPy)  
23. GmdhPy 0.1.1a0 on PyPI \- Libraries.io \- security & maintenance data for open source software, accessed December 7, 2025, [https://libraries.io/pypi/GmdhPy](https://libraries.io/pypi/GmdhPy)  
24. GMDH Neural Network-Based Enhanced Data- Driven Adaptive Control Design for Unknown Nonlinear Systems in the Presence of Quantiz, accessed December 7, 2025, [https://tjee.tabrizu.ac.ir/article\_18139\_ee94fb9ee36a493b8820029f4410ce3a.pdf?lang=en](https://tjee.tabrizu.ac.ir/article_18139_ee94fb9ee36a493b8820029f4410ce3a.pdf?lang=en)  
25. Time Scale Control Using Dynamic GMDH Neural Network Forecasting Based on Real Measurement Data \- MDPI, accessed December 7, 2025, [https://www.mdpi.com/2076-3417/15/12/6932](https://www.mdpi.com/2076-3417/15/12/6932)  
26. (PDF) Time Scale Control Using Dynamic GMDH Neural Network Forecasting Based on Real Measurement Data \- ResearchGate, accessed December 7, 2025, [https://www.researchgate.net/publication/392856969\_Time\_Scale\_Control\_Using\_Dynamic\_GMDH\_Neural\_Network\_Forecasting\_Based\_on\_Real\_Measurement\_Data](https://www.researchgate.net/publication/392856969_Time_Scale_Control_Using_Dynamic_GMDH_Neural_Network_Forecasting_Based_on_Real_Measurement_Data)  
27. ANFIS (Adaptive Neuro-Fuzzy Inference System) | by Adnan Mazraeh \- Medium, accessed December 7, 2025, [https://medium.com/@adnan.mazraeh1993/anfis-adaptive-neuro-fuzzy-inference-system-abbba3ecb68f](https://medium.com/@adnan.mazraeh1993/anfis-adaptive-neuro-fuzzy-inference-system-abbba3ecb68f)  
28. A comparative study of neuro-fuzzy and neural network models in predicting length of stay in university hospital \- NIH, accessed December 7, 2025, [https://pmc.ncbi.nlm.nih.gov/articles/PMC11948827/](https://pmc.ncbi.nlm.nih.gov/articles/PMC11948827/)  
29. An Implementation of the State-Adaptive Neuro-Fuzzy Inference System (S-ANFIS) based on Pytorch. Also Repository to my package "sanfis". \- GitHub, accessed December 7, 2025, [https://github.com/gregorLen/S-ANFIS-PyTorch](https://github.com/gregorLen/S-ANFIS-PyTorch)  
30. HyperKAN: Kolmogorov–Arnold Networks Make Hyperspectral Image Classifiers Smarter, accessed December 7, 2025, [https://www.mdpi.com/1424-8220/24/23/7683](https://www.mdpi.com/1424-8220/24/23/7683)  
31. The art of setting learning rate \- Medium, accessed December 7, 2025, [https://medium.com/better-ml/the-art-of-setting-learning-rate-eff11ac0a737](https://medium.com/better-ml/the-art-of-setting-learning-rate-eff11ac0a737)  
32. Why Warmup the Learning Rate? Underlying Mechanisms and Improvements \- arXiv, accessed December 7, 2025, [https://arxiv.org/html/2406.09405v1](https://arxiv.org/html/2406.09405v1)  
33. Differentiable hierarchical and surrogate gradient search for spiking neural networks, accessed December 7, 2025, [https://papers.neurips.cc/paper\_files/paper/2022/file/9e8c2895db691eaab85af37bddee75aa-Paper-Conference.pdf](https://papers.neurips.cc/paper_files/paper/2022/file/9e8c2895db691eaab85af37bddee75aa-Paper-Conference.pdf)  
34. Fine-Tuning Surrogate Gradient Learning for Optimal Hardware Performance in Spiking Neural Networks \- arXiv, accessed December 7, 2025, [https://arxiv.org/html/2402.06211v1](https://arxiv.org/html/2402.06211v1)  
35. jeshraghian/snntorch: Deep and online learning with spiking neural networks in Python, accessed December 7, 2025, [https://github.com/jeshraghian/snntorch](https://github.com/jeshraghian/snntorch)  
36. Reducing Oversmoothing in Graph Neural Networks by Changing the Activation Function \- IIT@Demokritos, accessed December 7, 2025, [https://www.iit.demokritos.gr/wp-content/uploads/2023/12/FAIA-372-FAIA230400.pdf](https://www.iit.demokritos.gr/wp-content/uploads/2023/12/FAIA-372-FAIA230400.pdf)  
37. Oversmoothing Alleviation in Graph Neural Networks: A Survey and Unified View \- arXiv, accessed December 7, 2025, [https://arxiv.org/html/2405.01663v2](https://arxiv.org/html/2405.01663v2)  
38. Deep Graph Attention Networks \- IEEE Xplore, accessed December 7, 2025, [https://ieeexplore.ieee.org/document/10817866/](https://ieeexplore.ieee.org/document/10817866/)  
39. Implementation and Understanding of Graph Neural Networks(GNN) | by Abdul Rehman | Red Buffer | Medium, accessed December 7, 2025, [https://medium.com/red-buffer/implementation-and-understanding-of-graph-neural-networks-gnn-54084c8a0e24](https://medium.com/red-buffer/implementation-and-understanding-of-graph-neural-networks-gnn-54084c8a0e24)  
40. Kolmogorov-Arnold Networks (KAN): A Powerful Alternative to Traditional Neural Networks, accessed December 7, 2025, [https://deepfa.ir/en/blog/kolmogorov-arnold-networks-kan-neural-networks](https://deepfa.ir/en/blog/kolmogorov-arnold-networks-kan-neural-networks)  
41. KAN: Kolmogorov–Arnold Networks \- arXiv, accessed December 7, 2025, [https://arxiv.org/html/2404.19756v3](https://arxiv.org/html/2404.19756v3)  
42. \[2405.12832\] Wav-KAN: Wavelet Kolmogorov-Arnold Networks \- arXiv, accessed December 7, 2025, [https://arxiv.org/abs/2405.12832](https://arxiv.org/abs/2405.12832)