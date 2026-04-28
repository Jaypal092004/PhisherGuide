import torch
import torch.nn as nn
import string

class URLSequenceModel(nn.Module):
    def __init__(self, vocab_size=len(string.printable), embedding_dim=32, hidden_dim=64, num_layers=1):
        super(URLSequenceModel, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        # 1D CNN for local pattern extraction
        self.conv1d = nn.Conv1d(in_channels=embedding_dim, out_channels=64, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.maxpool = nn.MaxPool1d(kernel_size=2)
        
        # LSTM for sequential dependencies
        self.lstm = nn.LSTM(input_size=64, hidden_size=hidden_dim, num_layers=num_layers, batch_first=True, bidirectional=True)
        
        # Classifier
        self.fc1 = nn.Linear(hidden_dim * 2, 32)
        self.dropout = nn.Dropout(0.5)
        self.fc2 = nn.Linear(32, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # x shape: (batch_size, seq_len)
        embedded = self.embedding(x)  # (batch_size, seq_len, embedding_dim)
        
        # CNN expects (batch_size, channels, seq_len)
        embedded = embedded.transpose(1, 2)
        conv_out = self.conv1d(embedded)
        conv_out = self.relu(conv_out)
        conv_out = self.maxpool(conv_out)
        
        # LSTM expects (batch_size, seq_len, input_size)
        conv_out = conv_out.transpose(1, 2)
        lstm_out, (hidden, cell) = self.lstm(conv_out)
        
        # Use the final hidden states of both directions
        hidden_cat = torch.cat((hidden[-2,:,:], hidden[-1,:,:]), dim=1)
        
        out = self.fc1(hidden_cat)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        return self.sigmoid(out).squeeze(1)

def char_to_index(url: str, max_len: int = 200) -> torch.Tensor:
    """Helper to convert URL string to tensor of character indices."""
    vocab = {char: idx + 1 for idx, char in enumerate(string.printable)}
    indices = [vocab.get(c, 0) for c in url[:max_len]]
    # Pad to max_len
    if len(indices) < max_len:
        indices += [0] * (max_len - len(indices))
    return torch.tensor([indices], dtype=torch.long)
