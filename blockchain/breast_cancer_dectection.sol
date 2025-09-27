// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/*
  Prediction registry contract.
  Stores a bytes32 hash for each stored encrypted record,
  an off-chain pointer (cid or path), and a model version string.
  The contract emits events on addition.
*/
contract BreastCancerDetection {
    struct Record {
        bytes32 recordHash;    // SHA-256 of encrypted record (32 bytes)
        string cid;            // IPFS CID or off-chain path
        string modelVersion;   // version identifier of the model
        address submitter;     // who submitted
        uint256 timestamp;     // block timestamp
    }

    Record[] public records;
    mapping(bytes32 => uint256) public recordIndex; // bytes32 -> index+1 (0 means not found)

    event RecordAdded(
        uint256 indexed index,
        bytes32 indexed recordHash,
        string cid,
        string modelVersion,
        address indexed submitter,
        uint256 timestamp
    );

    // Add a new record; prevents duplicates by hash
    function addRecord(bytes32 _recordHash, string calldata _cid, string calldata _modelVersion) external {
        require(_recordHash != bytes32(0), "Invalid hash");
        require(recordIndex[_recordHash] == 0, "Record already exists");

        Record memory r = Record({
            recordHash: _recordHash,
            cid: _cid,
            modelVersion: _modelVersion,
            submitter: msg.sender,
            timestamp: block.timestamp
        });

        records.push(r);
        uint256 idx = records.length - 1;
        recordIndex[_recordHash] = idx + 1;

        emit RecordAdded(idx, _recordHash, _cid, _modelVersion, msg.sender, block.timestamp);
    }

    // Read record by hash
    function getRecordByHash(bytes32 _recordHash) external view returns (Record memory) {
        uint256 idxPlus = recordIndex[_recordHash];
        require(idxPlus != 0, "Record not found");
        return records[idxPlus - 1];
    }

    // Count of records stored
    function count() external view returns (uint256) {
        return records.length;
    }
}
