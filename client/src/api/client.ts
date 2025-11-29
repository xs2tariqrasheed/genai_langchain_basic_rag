const API_BASE_URL = 'http://localhost:3001';

export interface DocumentInfo {
  id: string;
  name: string;
}

export interface ChatResponse {
  answer: string;
}

export const api = {
  async uploadPdf(file: File): Promise<{ document_id: string; filename: string }> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: 'POST',
      body: formData,
    });
    
    if (!response.ok) {
      throw new Error('Failed to upload PDF');
    }
    
    return response.json();
  },

  async listDocuments(): Promise<DocumentInfo[]> {
    const response = await fetch(`${API_BASE_URL}/documents`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch documents');
    }
    
    return response.json();
  },

  async selectDocument(documentId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/select-document/${documentId}`, {
      method: 'POST',
    });
    
    if (!response.ok) {
      throw new Error('Failed to select document');
    }
  },

  async chat(question: string, documentId?: string): Promise<ChatResponse> {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ question, document_id: documentId }),
    });
    
    if (!response.ok) {
      throw new Error('Failed to send chat message');
    }
    
    return response.json();
  },
};

