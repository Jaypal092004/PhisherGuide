import torch
import torch.nn.functional as F
from torch_geometric.nn import GATConv

class SenderGraphSAGE(torch.nn.Module):
    def __init__(self, num_node_features: int = 4, hidden_channels: int = 16, heads: int = 4):
        super(SenderGraphSAGE, self).__init__()
        self.conv1 = GATConv(num_node_features, hidden_channels, heads=heads)
        self.conv2 = GATConv(hidden_channels * heads, hidden_channels, heads=1)
        self.fc = torch.nn.Linear(hidden_channels, 1)

    def forward(self, x, edge_index):
        # x: [num_nodes, num_node_features]
        # edge_index: [2, num_edges]
        
        x = self.conv1(x, edge_index)
        x = F.elu(x)
        x = F.dropout(x, p=0.4, training=self.training)
        
        x = self.conv2(x, edge_index)
        x = F.elu(x)
        
        out = self.fc(x)
        return torch.sigmoid(out)

def build_dummy_graph(sender_features: list):
    """
    Helper to construct a tiny graph for inference if real graph isn't cached.
    sender_features: [domain_age, volume_24h, ip_rep, avg_rcpts]
    """
    # Just a single node self-loop for isolated inference
    x = torch.tensor([sender_features], dtype=torch.float)
    edge_index = torch.tensor([[0], [0]], dtype=torch.long)
    return x, edge_index
