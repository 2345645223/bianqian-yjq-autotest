package com.system.service;

import com.system.entity.OperationLog;
import com.system.mapper.OperationLogMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class OperationLogService {
    
    @Autowired
    private OperationLogMapper operationLogMapper;
    
    public void log(Long adminId, String operation, String module, String content, String ip) {
        OperationLog log = new OperationLog();
        log.setAdminId(adminId);
        log.setOperation(operation);
        log.setModule(module);
        log.setContent(content);
        log.setIp(ip);
        operationLogMapper.insert(log);
    }
    
    public List<OperationLog> findAll() {
        return operationLogMapper.findAll();
    }
}

