import React, { useState } from "react";

const UploadIcon = () => (
  <svg
    xmlns="http://www.w3.org/2000/svg"
    className="h-10 w-10 text-gray-400"
    fill="none"
    viewBox="0 0 24 24"
    stroke="currentColor"
  >
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
      d="M7 16a4 4 0 01-4-4V7a4 4 0 014-4h5l2 2h3a2 2 0 012 2v7a4 4 0 01-4 4H7z"
    />
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={2}
      d="M12 11v6m0 0l-3-3m3 3l3-3"
    />
  </svg>
);

export const FileUpload = ({ onDataChange }) => {
  const [fileName, setFileName] = useState(null);
  const [pastedText, setPastedText] = useState("");
  const [isDragging, setIsDragging] = useState(false);

  // File input handler with size validation
  const handleFileChange = (e) => {
    const file = e.target.files ? e.target.files[0] : null;
    if (file) {
      if (file.size > 10 * 1024 * 1024) {
        alert("File size exceeds 10MB limit.");
        e.target.value = "";
        return;
      }
      setFileName(file.name);
      setPastedText("");
      onDataChange({ file, text: "" });
    } else {
      setFileName(null);
      onDataChange({ file: null, text: pastedText });
    }
  };

  // Paste DNA sequence
  const handleTextChange = (e) => {
    const text = e.target.value;
    setPastedText(text);
    setFileName(null);
    onDataChange({ file: null, text });
  };

  // Drag & Drop handlers
  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) {
      if (file.size > 10 * 1024 * 1024) {
        alert("File size exceeds 10MB limit.");
        return;
      }
      setFileName(file.name);
      setPastedText("");
      onDataChange({ file, text: "" });
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => setIsDragging(false);

  return (
    <div>
      <h3 className="text-xl font-semibold text-gray-700 border-b pb-2 mb-4">
        4. Upload or Paste Genomic Data
      </h3>

      {/* File Upload Section */}
      <div
        className={`mt-1 flex justify-center px-6 pt-5 pb-6 border-2 rounded-md transition-colors ${
          isDragging
            ? "border-blue-500 bg-blue-50"
            : "border-gray-300 border-dashed"
        }`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
      >
        <div className="space-y-1 text-center">
          <UploadIcon />
          <div className="flex text-sm text-gray-600 justify-center items-center">
            <label
              htmlFor="file-upload"
              className="relative cursor-pointer bg-white rounded-md font-medium text-blue-600 hover:text-blue-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-blue-500"
            >
              <span>Upload a file</span>
              <input
                id="file-upload"
                name="file-upload"
                type="file"
                className="sr-only"
                onChange={handleFileChange}
                accept=".vcf,.fasta,.txt"
              />
            </label>
            <p className="pl-1">or drag and drop</p>
          </div>
          <p className="text-xs text-gray-500">
            VCF, FASTA, or TXT up to 10MB
          </p>
          {fileName && (
            <p className="text-sm font-semibold text-green-600 pt-2">
              File selected: {fileName}{" "}
              <button
                type="button"
                className="ml-2 text-red-500 text-xs underline"
                onClick={() => {
                  setFileName(null);
                  onDataChange({ file: null, text: "" });
                }}
              >
                Clear
              </button>
            </p>
          )}
        </div>
      </div>

      {/* Separator */}
      <div className="mt-6 relative">
        <div className="absolute inset-0 flex items-center" aria-hidden="true">
          <div className="w-full border-t border-gray-300" />
        </div>
        <div className="relative flex justify-center">
          <span className="px-2 bg-white text-sm text-gray-500">OR</span>
        </div>
      </div>

      {/* Text Paste Section */}
      <div className="mt-6">
        <label
          htmlFor="dna-paste"
          className="block text-sm font-medium text-gray-700"
        >
          Paste DNA Sequence
        </label>
        <div className="mt-1">
          <textarea
            id="dna-paste"
            name="dna-paste"
            rows={6}
            className="block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm font-mono"
            placeholder=">ExampleHeader_123&#10;ATCGGCTAGCTAGCTACG..."
            value={pastedText}
            onChange={handleTextChange}
            aria-describedby="dna-help"
          />
        </div>
        <p id="dna-help" className="mt-2 text-xs text-gray-500">
          You can paste your raw FASTA or similar format sequence data here.
        </p>
      </div>
    </div>
  );
};
