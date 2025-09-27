// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;



contract PredictionRegistry {
    struct Record {
        address submitter;
        bytes32 patientHash;   // sha256(patient_id + salt)
        bytes32 recordHash;    // keccak256(ciphertext)
        string  uri;           // IPFS cid or local path string
        string  modelVersion;  // e.g. "v1.0"
        uint256 timestamp;
    }

    uint256 public counter;
    mapping(uint256 => Record) public records;

    event RecordAdded(
        uint256 indexed id,
        address indexed submitter,
        bytes32 indexed patientHash,
        bytes32 recordHash,
        string uri,
        string modelVersion,
        uint256 timestamp
    );

    function addRecord(
        bytes32 patientHash,
        bytes32 recordHash,
        string calldata uri,
        string calldata modelVersion
    ) external returns (uint256 id) {
        id = ++counter;
        records[id] = Record({
            submitter: msg.sender,
            patientHash: patientHash,
            recordHash: recordHash,
            uri: uri,
            modelVersion: modelVersion,
            timestamp: block.timestamp
        });
        emit RecordAdded(id, msg.sender, patientHash, recordHash, uri, modelVersion, block.timestamp);
    }
}
